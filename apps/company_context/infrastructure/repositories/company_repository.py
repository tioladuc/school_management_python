from urllib import request

from ..orm.models import CompanyModel
from ..mappers.company_mapper import CompanyMapper
from apps.company_context.infrastructure.utilities.initialize_company import (
    drop_database,
    preparer_company_database_basic_tables,
    prepare_sample_data_for_school,
    preparer_data_for_school_from_another_school,
    prepare_empty_tables_for_school,
    backup_company_database,
)


class CompanyRepository:
    def create_database(self, company_id):
            try:
                obj = CompanyModel.objects.get(pk=company_id)
                obj.tenant_database
            except CompanyModel.DoesNotExist:
                return None

    def drop_database(self, company_id):
            try:
                obj = CompanyModel.objects.get(pk=company_id)
            except CompanyModel.DoesNotExist:
                return None
    
    def delete(self, company_id):
        print('MMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMM')
        obj = CompanyModel.objects.get(pk=company_id)
        print('MMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMM 4444444444444444444444444444444')
        return CompanyModel.objects.filter(
                    id=company_id
                ).delete()
        try:
            drop_database(obj.alias, obj.tenant_database)
        except CompanyModel.DoesNotExist:
            print('MMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMM 222222222222222222222222')
            return CompanyModel.objects.filter(
                        id=company_id
                    ).delete()
        
        
        print('MMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMM 4444444444444444444444444444444')
        return CompanyModel.objects.filter(
            id=company_id
        ).delete()
            
    def get(self, company_id):
        try:
            return CompanyMapper.to_domain(CompanyModel.objects.get(pk=company_id))
        except CompanyModel.DoesNotExist:
            return None

    def save(self, company):
        obj = (
            CompanyModel.objects.filter(pk=company.id).first()
            if company.id
            else CompanyModel()
        )
        CompanyMapper.to_model(company, obj)
        obj.save()
        company.id = obj.id
        return CompanyMapper.to_domain(obj)

    def exists_by_code(self, code):
        return CompanyModel.objects.filter(code=code.strip().upper()).exists()

    def get_by_code(self, code):
        return CompanyModel.objects.filter(code=code.strip().upper()).first()

    def get_search(self, search=None, db_alias="default"):
        querySet = CompanyModel.objects.using(self._db_alias(db_alias))
        if search is None:
            return querySet.all()
        if  isinstance(search, dict):
            return querySet.filter(**search)
        return querySet.filter(search)

    def search(self, search="", status=None):
        qs = CompanyModel.objects.all()
        if search:
            qs = qs.filter(name__icontains=search) | qs.filter(code__icontains=search)
        if status:
            qs = qs.filter(status=status)

        print('dododododo dodododo dododo')
        sample_companies = [
            {
                "id": "1",
                "code": "COMP001",
                "name": "Learning Kids Québec",
                "email": "contact@learningkids.ca",
                "phone": "514-555-1001",
                "address": "123 Rue Sainte-Catherine, Montréal, QC, Canada",
                "status": "ACTIVE",
                "tenant_database": "tenant_comp001",
                "alias": "tenant001",
            },
            {
                "id": "2",
                "code": "COMP002",
                "name": "Montreal Academy",
                "email": "info@montrealacademy.ca",
                "phone": "514-555-1002",
                "address": "456 Boulevard René-Lévesque, Montréal, QC, Canada",
                "status": "ACTIVE",
                "tenant_database": "tenant_comp002",
                "alias": "tenant002",
            },
            {
                "id": "3",
                "code": "COMP003",
                "name": "Quebec Education Group",
                "email": "admin@qeg.ca",
                "phone": "418-555-1003",
                "address": "789 Grande Allée, Québec, QC, Canada",
                "status": "ACTIVE",
                "tenant_database": "tenant_comp003",
                "alias": "tenant003",
            },
            {
                "id": "4",
                "code": "COMP004",
                "name": "Northern Schools Inc.",
                "email": "contact@northernschools.ca",
                "phone": "204-555-1004",
                "address": "100 Main Street, Winnipeg, MB, Canada",
                "status": "SUSPENDED",
                "tenant_database": "tenant_comp004",
                "alias": "tenant004",
            },
            {
                "id": "5",
                "code": "COMP005",
                "name": "Prairie Learning Center",
                "email": "info@prairielearning.ca",
                "phone": "780-555-1005",
                "address": "200 Jasper Avenue, Edmonton, AB, Canada",
                "status": "ACTIVE",
                "tenant_database": "tenant_comp005",
                "alias": "tenant005",
            },
            {
                "id": "6",
                "code": "COMP006",
                "name": "Alberta Education Services",
                "email": "contact@abeducation.ca",
                "phone": "403-555-1006",
                "address": "300 8 Avenue SW, Calgary, AB, Canada",
                "status": "TERMINATED",
                "tenant_database": "tenant_comp006",
                "alias": "tenant006",
            },
        ]
        return [CompanyMapper.to_domain(x) for x in qs.order_by("name")]
        # return [CompanyMapper.to_domain(x) for x in sample_companies]





    ##OK
    def initialize_company_bd_with_empty_basic_tables(self, company_id):
        try:
            obj = CompanyModel.objects.get(pk=company_id)
            preparer_company_database_basic_tables(obj.tenant_database)
            return True
        except CompanyModel.DoesNotExist:
            return False

    ##OK
    def prepare_sample_data_for_school(self, company_id):
        try:
            obj = CompanyModel.objects.get(pk=company_id)
            prepare_sample_data_for_school(obj.tenant_database)
            return True
        except CompanyModel.DoesNotExist:
            return False
    
    ##OK
    def prepare_empty_tables_for_school(self, company_id):
        try:
            obj = CompanyModel.objects.get(pk=company_id)
            prepare_empty_tables_for_school(obj.tenant_database)
            return True
        except CompanyModel.DoesNotExist:
            return False

    ##OK
    def drop_database(self, company_id):
        try:
            obj = CompanyModel.objects.get(pk=company_id)
            drop_database(obj.alias, obj.tenant_database)
            return True
        except CompanyModel.DoesNotExist:
            return False

    ##OK
    def backup_company_database(self, company_id):
        try:
            obj = CompanyModel.objects.get(pk=company_id)
            backup_company_database(obj.tenant_database)
            return True
        except CompanyModel.DoesNotExist:
            return False

    ##OK
    def create_school_from_school(self, company_id, school_code):
        try:
            obj = CompanyModel.objects.get(pk=company_id)
            preparer_data_for_school_from_another_school(obj.tenant_database, school_code)
            return True
        except CompanyModel.DoesNotExist:
            return False