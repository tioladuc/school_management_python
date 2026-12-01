from django.contrib import messages
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View

from apps.company_context.application.commands.create_company import CreateCompanyCommand
from apps.company_context.application.commands.update_company import UpdateCompanyCommand
from apps.company_context.application.dto.school_dto import SchoolDto
from apps.company_context.application.dto.user_in_dto import UserInDto
from apps.company_context.application.queries.search_company import SearchCompanyQuery
from apps.company_context.application.queries.get_company import GetCompanyQuery
from apps.company_context.web.utilities.url_route_name import UrlRouteName

from ..forms.company_form import CompanyForm
from ..company_service import (get_company_service, get_school_service, update_company_tenant_database)

from django.shortcuts import redirect
from django.views.decorators.csrf import csrf_exempt
from apps.company_context.infrastructure.orm.models import CompanyModel
from django.utils.decorators import method_decorator


class CompanyErrorView(View):

    template_name = "company_context/company_error.html"

    def get(self, request):
        return render(
            request,
            self.template_name,
            {},
        )
    def post(self, request):
        return render(
            request,
            self.template_name,
            {},
        )

class CompanyLoginView(View):

    template_name_login = "company_context/company_login.html"
    template_name_home = "company_context/company_dashboard.html"

    def get(self, request):
        service = get_company_service()
        db_alias = request.session.get("alias")
        print("bingo we got the alias ???????????????????????????", db_alias)
        #schools = get_school_service().get_all(SchoolDto, request.session.get("alias"))
        return render(
            request,
            self.template_name_login,
            {
                "schools": get_school_service().get_all(SchoolDto, request.session.get("alias")), #service.getSchools(), 
                "profiles": service.getProfiles(),
            },
        )

    def post(self, request):
        # 1. Read data coming from the HTML form
        school_id = request.POST.get("school_id")
        profile = request.POST.get("profile")
        username = request.POST.get("username")
        password = request.POST.get("password")

        # 2. Get application service
        service = get_company_service()

        # 3. Send the data to the application layer
        est_valid = service.loginBeta(request, request.session.get("alias"), school_id, profile, username, password)
        """userInDto = UserInDto(
            company_code=request.session.get("company_code"),
            school_id=school_id,
            profile=profile,
            username=username,
            password=password,
        )
        result = service.login(userInDto)"""
        
        # 4. Handle the result
        if not est_valid: #result.success:
            return render(
                request,
                self.template_name_login,
                {
                    "schools": get_school_service().get_all(SchoolDto, request.session.get("alias")), #service.getSchools(),
                    "profiles": service.getProfiles(),
                    "error": request.session.get("message"), #result.message,
                },
            )
        
        # 5. Login successful
        """request.session["school_id"] = school_id
        request.session["profile"] = profile
        request.session["user_data"] = result.user_data
        request.session["alias"] = result.alias
        request.session["logged-in"] = True
        print(request.session)
        print("duclair tiotsop lambou et toi toi toi toi")"""
        request.session["logged-in"] = True
        request.session["school_id"] = school_id
        return redirect(UrlRouteName.COMPANIES_LIST_NAME)#(self.template_name_home)

class CompanyPasswordResetView(View):

    template_name = "company_context/company_passwordreset.html"

    def get(self, request):
        service = get_company_service()
        return render(
            request,
            self.template_name,
            {
                "schools": get_school_service().get_all(SchoolDto, request.session.get("alias")), #service.getSchools(),
                "profiles": service.getProfiles(),
            },
        )

    def post(self, request):
        service = get_company_service()
        return render(
            request,
            self.template_name,
            {
                "schools": get_school_service().get_all(SchoolDto, request.session.get("alias")), #service.getSchools(),
                "profiles": service.getProfiles(),
            },
        )

class CompanyCreateAccountView(View):

    template_name = "company_context/company_newaccount.html"

    def get(self, request):
        service = get_company_service()
        print(service.getProfiles())
        return render(
            request,
            self.template_name,
            {
                "schools": get_school_service().get_all(SchoolDto, request.session.get("alias")), #service.getSchools(),
                "profiles": service.getProfiles(),
            },
        )

    def post(self, request):
        service = get_company_service()
        print(request.POST)
        return render(
            request,
            self.template_name,
            {
                "schools": get_school_service().get_all(SchoolDto, request.session.get("alias")), #service.getSchools(),
                "profiles": service.getProfiles(),
            },
        )

class CompanyListView(View):

    template_name = "company_context/company_list.html"

    def get(self, request):
        service = get_company_service()

        companies = service.search(SearchCompanyQuery("", None))

        return render(
            request,
            self.template_name,
            {
                "companies": companies,
            },
        )

class CompanyCreateView(View):

    template_name = "company_context/company_form.html"

    def get(self, request):
        form = CompanyForm()

        return render(
            request,
            self.template_name,
            {
                "form": form,
                "title": "Create Company",
            },
        )

    def post(self, request):
        form = CompanyForm(request.POST)

        if not form.is_valid():
            return render(
                request,
                self.template_name,
                {
                    "form": form,
                    "title": "Create Company",
                },
            )

        service = get_company_service()

        try:
            service.create(CreateCompanyCommand(
                code=form.cleaned_data["code"],
                name=form.cleaned_data["name"],
                email=form.cleaned_data["email"],
                phone=form.cleaned_data["phone"],
                address=form.cleaned_data["address"],
                #status=form.cleaned_data["status"],
                alias=form.cleaned_data["alias"],
                tenant_database=form.cleaned_data["tenant_database"],)
            )

            update_company_tenant_database(form.cleaned_data["alias"], form.cleaned_data["tenant_database"], request)

            messages.success(
                request,
                "Company created successfully.",
            )

            return redirect(UrlRouteName.COMPANIES_LIST_NAME)

        except Exception as exc:
            form.add_error(None, str(exc))

            return render(
                request,
                self.template_name,
                {
                    "form": form,
                    "title": "Create Company",
                },
            )

class CompanyUpdateView(View):

    template_name = "company_context/company_form.html"

    def get(self, request, company_id):

        service = get_company_service()
        
        company = service.get(GetCompanyQuery(company_id=company_id))

        if company is None:
            return redirect(UrlRouteName.COMPANIES_LIST_NAME)

        form = CompanyForm(
            initial={
                "code": company.code,
                "name": company.name,
                "email": company.email,
                "phone": company.phone,
                "address": company.address,
                "status": company.status,
                "tenant_database": company.tenant_database,
                "alias": company.alias,
            }
        )

        return render(
            request,
            self.template_name,
            {
                "form": form,
                "title": "Update Company",
                "company": company,
            },
        )

    def post(self, request, company_id):

        form = CompanyForm(request.POST)

        if not form.is_valid():
            return render(
                request,
                self.template_name,
                {
                    "form": form,
                    "title": "Update Company",
                },
            )

        service = get_company_service()

        try:
            
            service.update(UpdateCompanyCommand(
                company_id=company_id,
                #code=form.cleaned_data["code"],
                name=form.cleaned_data["name"],
                email=form.cleaned_data["email"],
                phone=form.cleaned_data["phone"],
                address=form.cleaned_data["address"],
                #status=form.cleaned_data["status"],
                alias=form.cleaned_data["alias"],
                tenant_database=form.cleaned_data["tenant_database"],)
            )

            update_company_tenant_database(form.cleaned_data["alias"], form.cleaned_data["tenant_database"], request)

            messages.success(
                request,
                "Company updated successfully.",
            )

            return redirect(UrlRouteName.COMPANIES_LIST_NAME)

        except Exception as exc:
            form.add_error(None, str(exc))

            return render(
                request,
                self.template_name,
                {
                    "form": form,
                    "title": "Update Company",
                },
            )

class CompanyManageBDView(View):

    template_name = "company_context/company_manage_bd.html"

    def get(self, request, company_id):

        service = get_company_service()
        
        company = service.get(GetCompanyQuery(company_id=company_id))

        if company is None:
            return redirect(UrlRouteName.COMPANIES_LIST_NAME)

        return render(
            request,
            self.template_name,
            {
                "company": company,
                "message": '',
            },
        )

    def post(self, request, company_id):

        service = get_company_service()
        company = service.get(GetCompanyQuery(company_id=company_id))
        
        operation = request.POST.get("operation")
        message = ''
        
        if(operation == "Create DB with Basic Tables"):
            service.initialize_company_bd_with_empty_basic_tables(company_id)
            update_company_tenant_database(company.alias, company.tenant_database, request, delete_alias=False)
            message = 'Company database created successfully.'
        elif(operation == "Create BD Tables for School"):
            #service.initialize_company_bd_with_empty_basic_tables(company_id)
            service.prepare_empty_tables_for_school(company_id)
            update_company_tenant_database(company.alias, company.tenant_database, request, delete_alias=False)
            message = 'Company database created and initialized successfully.'
        elif(operation == "Sample Data"):
            service.prepare_sample_data_for_school(company_id)
            update_company_tenant_database(company.alias, company.tenant_database, request, delete_alias=False)
            message = 'Company sample data inserted successfully.'
        elif(operation == 'Drop Database'):
            service.drop_database(company_id)
            update_company_tenant_database(company.alias, company.tenant_database, request, delete_alias=True)
            message = 'Company database dropped successfully.'
        elif(operation == 'Restore Backup'):
            update_company_tenant_database(company.alias, company.tenant_database, request, delete_alias=False)
            message = 'Company database restored successfully.'
        
        
        try:
            #service.delete_company(company_id)

            messages.success(
                request,
                "Company deleted successfully.",
            )

        except Exception as exc:
            messages.error(
                request,
                str(exc),
            )

        return render(
            request,
            self.template_name,
            {
                "company": company,
                "message": message,
                "operation": operation,
            },
        )
        #return redirect(UrlRouteName.COMPANIES_LIST_NAME)

class CompanyDeleteView(View):

    template_name = "company_context/company_confirm_delete.html"

    def get(self, request, company_id):

        service = get_company_service()
        service.initialize_company_bd_with_empty_basic_tables(company_id)
        
        # print('before company creation bd+++')
        # service.create_school_from_scratch(company_id)
        # print('after company creation bd++++')

        company = service.get(GetCompanyQuery(company_id=company_id))

        if company is None:
            return redirect(UrlRouteName.COMPANIES_LIST_NAME)

        return render(
            request,
            self.template_name,
            {
                "company": company,
            },
        )

    def post(self, request, company_id):

        service = get_company_service()

        try:
            company = service.get(GetCompanyQuery(company_id=company_id))
            update_company_tenant_database(company.alias, company.tenant_database, request, delete_alias=True)
            service.delete(GetCompanyQuery(company_id=company_id))

            messages.success(
                request,
                "Company deleted successfully.",
            )

        except Exception as exc:
            messages.error(
                request,
                str(exc),
            )

        return redirect(UrlRouteName.COMPANIES_LIST_NAME)

@method_decorator(csrf_exempt, name="dispatch")
class CompanyEntryView(View):

    def post(self, request):

        company_code = request.POST.get("company_code")

        if not company_code:
            return redirect(UrlRouteName.ERROR_NAME)

        company = CompanyModel.objects.filter(code=company_code).first()

        if not company:
            return redirect(UrlRouteName.ERROR_NAME)

        request.session["company_code"] = company_code

        return redirect(UrlRouteName.LOGIN_NAME)

    def get(self, request):
        return redirect(UrlRouteName.ERROR_NAME)
