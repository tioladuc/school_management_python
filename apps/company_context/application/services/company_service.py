import re

from apps.company_context.application.dto.academic_year_dto import AcademicYearDto
from apps.company_context.application.dto.parent_dto import ParentDto
from apps.company_context.application.dto.staff_dto import StaffDto
from apps.company_context.application.dto.student_dto import StudentDto
from apps.company_context.application.dto.yearly_staff_dto import YearlyStaffDto
from apps.company_context.application.services.school_service import SchoolApplicationService

from ...domain.entities.company import Company
from ...domain.value_objects.company_code import CompanyCode
from ...domain.services.company_domain_service import CompanyDomainService
from ...domain.services.company_activation_service import CompanyActivationService
from ...domain.services.company_suspension_service import CompanySuspensionService
from ...domain.exceptions import ConflictError, NotFoundError
from ..dto.company_dto import CompanyDto
from types import SimpleNamespace
from django.contrib.auth import authenticate

class CompanyApplicationService:
    STAFF = 'STAFF'
    STUDENT = 'STUDENT'
    PARENT = 'PARENT'
    SUPERADMIN = 'SUPERADMIN'

    def __init__(self, companies, events=None):
        self.companies = companies
        self.events = events

    def create(self, command):
        if self.companies.exists_by_code(command.code):
            raise ConflictError('Company code already exists.')
        company = Company(None, CompanyCode(command.code), command.name.strip(), command.email.strip(), command.phone.strip(), command.address.strip())
        company = self.companies.save(company)
        return self.to_dto(company)

    def update(self, command):
        company = self.companies.get(command.company_id)
        if company is None: raise NotFoundError('Company not found.')
        CompanyDomainService.ensure_active(company)
        company.name, company.email, company.phone, company.address, company.tenant_database = command.name.strip(), command.email.strip(), command.phone.strip(), command.address.strip(), command.tenant_database.strip()
        return self.to_dto(self.companies.save(company))

    def activate(self, command):
        company = self.companies.get(command.company_id)
        if company is None: raise NotFoundError('Company not found.')
        return self.to_dto(self.companies.save(CompanyActivationService().activate(company)))

    def suspend(self, command):
        company = self.companies.get(command.company_id)
        if company is None: raise NotFoundError('Company not found.')
        return self.to_dto(self.companies.save(CompanySuspensionService().suspend(company)))

    def delete(self, command):
            print('FFFFFFFFFFFFFFFFFFFFFFFFFFFF', command.company_id)
            #print('DDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDD')
            #company = self.companies.get(command.company_id)
            #print('DDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDD UUUUUUUUUUUUUU')
            #if company is None: raise NotFoundError('Company not found.')
            return self.companies.delete(command.company_id)

    def get(self, query):
        company = self.companies.get(query.company_id)
        if company is None: raise NotFoundError('Company not found.')
        return self.to_dto(company)

    def search(self, query):
        return [self.to_dto(c) for c in self.companies.search(query.search, query.status)]
    
    def getProfiles(self):
        return [
            {'value': self.STAFF, 'label': 'Staff / Personnel'},
            {'value': self.STUDENT, 'label': 'Student / Eleve'},
            {'value': self.PARENT, 'label': 'Parent'},
            {'value': self.SUPERADMIN, 'label': 'Super-Administrator'}
        ]
    def getStaffProfiles(self):
        return [
            {'value': 'TEACHER', 'label': 'Teacher'},
            {'value': 'ACCOUNTANT', 'label': 'Accountant'},
            {'value': 'HEADMASTER', 'label': 'Head Master'},
            {'value': 'ASSISTANT', 'label': 'Administrative Assistant'}
        ]

    """def getSchools(self):
        return [
            {"value": "SCH_FDL_001", "label": "Collège François-de-Laval"},
            {"value": "SCH_STP_002", "label": "St-Patrick's High School"},
            {"value": "SCH_URS_003", "label": "École des Ursulines de Québec"},
            {"value": "SCH_STR_004", "label": "École Secondaire Saint-Roch"},
            {"value": "SCH_GAR_005", "label": "Collège Garneau"}
        ]"""

    def login(self, userInDto):
        print(userInDto.company_code , "========666666666666666")
        company = self.companies.get_by_code(userInDto.company_code)
        print(company)
        if company is None:
            return {"success": False, "message": "Company not found."}
        if company.status != "ACTIVE":
            return {"success": False, "message": "Company is not active."}
        # Here you would typically check the user's credentials against a user repository
        # For this example, we'll assume the login is successful if the company is active
        data = {"success": True, "message": "Login successful.", "user_data": None, "alias": company.alias}
        return SimpleNamespace(**data)
        return {"success": True, "message": "Login successful.", "user_data": None}

    def loginBeta(self, request, alias, school_id, profile_key, login, password):
        """print('DUCLAIR TIOTSOP LAMBOU ====================' + alias)
        data = {"success": True, "message": "Login successful.", "user_data": None, "alias": alias}
        return SimpleNamespace(**data)"""
        resultProfile = next((item for item in self.getProfiles() if item["value"] == profile_key), None)
        print('TOTOTOTOTOTOTOTOTTOTOTOT', resultProfile)
        request.session["logged-in"] = False

        if resultProfile is None:
            return False

        data = SchoolApplicationService().get_search(AcademicYearDto, {"status":"ACTIVE"}, alias)
        if data is None or len(data) != 1:
            request.session["academic_year_id"] = "-1"
        else:
            request.session["academic_year_id"] = data[0].id
        
        if resultProfile['value'] == self.PARENT:
            return self._loginParent(request, alias, school_id, resultProfile, login, password)
        
        if resultProfile['value'] == self.STAFF:
            return self._loginStaff(request, alias, school_id, resultProfile, login, password)
        
        if resultProfile['value'] == self.STUDENT:
            return self._loginStudent(request, alias, school_id, resultProfile, login, password)
        
        if resultProfile['value'] == self.SUPERADMIN:
            return self._loginSuperadmin(request, alias, school_id, resultProfile, login, password)
                
        return True

    def _loginParent(self, request, alias, school_id, resultProfile, login, password):
        service = SchoolApplicationService()
        data = None
        if "@" in login:
            data = service.get_search(ParentDto, {"email":login, "password":password, "status":"ACTIVE"}, alias)
        elif self.check_phone_number(login.strip()):
            data = service.get_search(ParentDto, {"phone":login, "password":password, "status":"ACTIVE"}, alias)

        if data is None or len(data) != 1:
            return False #self.login_exception(request, school_id, resultProfile, self.PARENT, alias, None)
        else:
            request.session["school_id"] = school_id
            request.session["profile"] = resultProfile['value']
            request.session["profile_name"] = resultProfile['label']
            request.session["profile_real"] = self.PARENT
            request.session["user_data"] = data[0].to_dict()
            request.session["alias"] = alias
            request.session["logged-in"] = True
            return True    

    def _loginStaff(self, request, alias, school_id, resultProfile, login, password):
        service = SchoolApplicationService()
        data:list = {} 
        if "@" in login:
            data = service.get_search(StaffDto, {"email":login, "password":password, "status":"ACTIVE"}, alias)
        elif self.check_phone_number(login):
            data = service.get_search(StaffDto, {"phone":login, "password":password, "status":"ACTIVE"}, alias)

        print(data, type(data).__name__)  
        print("BONGO BINGO BINGO ", len(data))
        if data is None or len(data) != 1:
            print('duclair tiotsop tiotsop++9999')
            return False #self.login_exception(request, school_id, resultProfile, "", alias, None)
        else:
            print('duclair tiotsop tiotsop++9999====')
            ac_yr_staff = service.get_search(YearlyStaffDto, {"academic_year_id":request.session["academic_year_id"], "staff_id":data[0].id, "status":"ACTIVE"}, alias)
            request.session["school_id"] = school_id
            request.session["profile"] = resultProfile['value']
            request.session["profile_name"] = resultProfile['label']
            request.session["profile_real"] = None if (ac_yr_staff is None or len(ac_yr_staff) != 1) else ac_yr_staff[0].profile
            request.session["yearly_profile"] = None if (ac_yr_staff is None or len(ac_yr_staff) != 1) else ac_yr_staff[0].to_dict()            
            request.session["user_data"] = data[0].to_dict()
            request.session["alias"] = alias
            request.session["logged-in"] = True
            print('HHHHHHHHHHHHHHHHHHHHH', request.session)
            for key, value in request.session.items():
                print(f"{key}: {value}")
            return True    
        return True

    def _loginStudent(self, request, alias, school_id, resultProfile, login, password):
        service = SchoolApplicationService()
        data = None 
        if "@" in login:
            data = service.get_search(StudentDto, {"email":login, "password":password, "status":"ACTIVE"}, alias)
        elif self.check_phone_number(login.strip()):
            data = service.get_search(StudentDto, {"phone":login, "password":password, "status":"ACTIVE"}, alias)
        else:
            data = service.get_search(StudentDto, {"gov_matricule":login, "password":password, "status":"ACTIVE"}, alias)
        
        if data is None or len(data) != 1:
            return self.login_exception(request, school_id, resultProfile, self.STUDENT, alias, None)
        else:
            request.session["school_id"] = school_id
            request.session["profile"] = resultProfile['value']
            request.session["profile_name"] = resultProfile['label']
            request.session["profile_real"] = self.STUDENT
            request.session["user_data"] = data[0].to_dict()
            request.session["alias"] = alias
            request.session["logged-in"] = True
            return True    

    def _loginSuperadmin(self, request, alias, school_id, resultProfile, login, password):
        user = authenticate(
            username=login,
            password=password
        )
        if user is not None:
            request.session["school_id"] = school_id
            request.session["profile"] = resultProfile['value']
            request.session["profile_name"] = resultProfile['label']
            request.session["profile_real"] = self.SUPERADMIN
            request.session["user_data"] = user
            request.session["alias"] = alias
            request.session["logged-in"] = True
            return True
        else:
            return self.login_exception(request, school_id, resultProfile, self.SUPERADMIN, alias, None)

    # For company database initialization and school creation
    def initialize_company_bd_with_empty_basic_tables(self, company_id):
        try:
            self.companies.initialize_company_bd_with_empty_basic_tables(company_id)
            return True
        except :
            return False
    
    def prepare_empty_tables_for_school(self, company_id):
        try:
            self.companies.prepare_empty_tables_for_school(company_id)
            return True
        except :
            return False 

    def prepare_sample_data_for_school(self, company_id):
        try:
            self.companies.prepare_sample_data_for_school(company_id)
            return True
        except :
            return False 
    
    def drop_database(self, company_id):
        try:
            self.companies.drop_database(company_id)
            return True
        except :
            return False 
    
    def backup_company_database(self, company_id):
        try:
            self.companies.backup_company_database(company_id)
            return True
        except :
            return False 


    def check_phone_number(self, phone:str):
        return bool(re.fullmatch(r"^\+?[\d\s()-]{10,20}$", phone.strip()))

    def login_exception(self, request, school_id, resultProfile, profile_real, alias, data):
        request.session["school_id"] = school_id
        request.session["profile"] = resultProfile['value']
        request.session["profile_name"] = resultProfile['label']
        request.session["profile_real"] = profile_real
        request.session["user_data"] = data
        request.session["alias"] = alias
        request.session["logged-in"] = True
        return True


    

    def create_school_from_scratch(self, company_id):
        try:
            self.companies.create_school_from_scratch(company_id)
            return True
        except :
            return False
    
    def create_school_from_school(self, company_id, school_code):
        try:
            self.companies.create_school_from_school(company_id, school_code)
            return True
        except :
            return False 

    


    
    @staticmethod
    def to_dto(c):
        return CompanyDto(c.id, c.code.value, c.name, c.email, c.phone, c.address, c.status, c.tenant_database, c.alias)
