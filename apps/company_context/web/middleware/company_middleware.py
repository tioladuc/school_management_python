from django.shortcuts import redirect

from apps.company_context.infrastructure.orm.company_model import CompanyModel
from apps.company_context.web.utilities.url_route_name import UrlRouteName

# from apps.company_context.infrastructure.repositories.company_repository import CompanyRepository

 

class CompanyMiddleware:

    EXCLUDED_PATHS = [
        "/" + UrlRouteName.LOGIN_PAGE,
        "/" + UrlRouteName.ERROR_PAGE,
        "/" + UrlRouteName.ADMIN_PAGE,
        "/" + UrlRouteName.PASSWORD_RESET_PAGE,
        "/" + UrlRouteName.CREATE_ACCOUNT_PAGE,
    ]

    EXCLUDED_PATHS_MUST_HAVE_COMPANY = [
            "/" + UrlRouteName.LOGIN_PAGE,
            "/" + UrlRouteName.PASSWORD_RESET_PAGE,
            "/" + UrlRouteName.CREATE_ACCOUNT_PAGE,
        ]

    company = None

    def __init__(self, get_response):
        self.get_response = get_response


    def __call__(self, request): 
        if "company_code" in request.POST:
            request.session["company_code"] = request.POST["company_code"]
            company_exists = self.check_company_existence(request)
            if not company_exists:
                return redirect(UrlRouteName.ERROR_NAME)
            
        if request.path.endswith(".ico"):
            print("===============TIOTSOP 00===============", request.path, request.POST.get("company_code"), request.session["company_code"], request.session["alias"])
            return self.get_response(request)
        #company_exists = self.check_company_existence(request)
        print("===============TIOTSOP 01===============", request.path, request.POST.get("company_code"), request.session["company_code"], request.session["alias"])
        # As we login from an outside website
        if request.path == "/":
            print("===============TIOTSOP 02===============", request.path, request.session["company_code"], request.session["alias"])
            company_exists = self.check_company_existence(request)
            if company_exists:
                print("===============TIOTSOP 03===============", request.path, request.session["company_code"], request.session["alias"])
                return redirect(UrlRouteName.LOGIN_NAME)
            else:
                print("===============TIOTSOP 04===============", request.path, request.session["company_code"], request.session["alias"])
                return redirect(UrlRouteName.ERROR_NAME)
        company_exists = "alias" in request.session
        print("===============TIOTSOP 05===============", request.path, company_exists, request.session["company_code"], request.session["alias"])
        
        if request.path.startswith(tuple(self.EXCLUDED_PATHS_MUST_HAVE_COMPANY)) and not company_exists:
            print("===============TIOTSOP 06===============", request.path, request.session["company_code"], request.session["alias"])
            return redirect(UrlRouteName.ERROR_NAME)
        
        # Skip protected checks for specific URLs
        print("===============TIOTSOP 07===============", request.path, request.session["company_code"], request.session["alias"])
        if request.path.startswith(tuple(self.EXCLUDED_PATHS)):
            print("===============TIOTSOP 08===============", request.path, request.session["company_code"], request.session["alias"])
            return self.get_response(request)

        # Authenticated user
        print("===============TIOTSOP 09===============", request.path, request.session["company_code"], request.session["alias"])
        if "logged-in" in request.session and request.session["logged-in"]: #request.user.is_authenticated:
            print("===============TIOTSOP 10===============", request.path, request.session["company_code"], request.session["alias"])
            return self.get_response(request)

        # Company already stored in session
        print("===============TIOTSOP 11===============", request.path, request.session["company_code"], request.session["alias"])
        company_code = request.session.get("company_code")
        print("===============TIOTSOP 12===============", request.path, request.session["company_code"], request.session["alias"])
        
        if company_code:
            print("===============TIOTSOP 13===============", request.path, request.session["company_code"], request.session["alias"])
            return redirect(UrlRouteName.LOGIN_NAME)
        
        # Company code sent in the request
        print("===============TIOTSOP 14===============", request.path, request.session["company_code"], request.session["alias"])
        company_code = request.POST.get("company_code")
        print("===============TIOTSOP 15===============", request.path, company_code, request.session["company_code"], request.session["alias"])
        if company_code:
            print("===============TIOTSOP 16===============", request.path, request.session["company_code"], request.session["alias"])
            company = CompanyModel.objects.filter(
                code=company_code
            ).first()
            print("===============TIOTSOP 17===============", request.path, request.session["company_code"], request.session["alias"])
            if company:
                print("===============TIOTSOP 18===============", request.path, request.session["company_code"], request.session["alias"])
                request.session["company_code"] = company_code
                return redirect(UrlRouteName.LOGIN_NAME)

        # Nothing found
        print("===============TIOTSOP 19===============", request.path, request.session["company_code"], request.session["alias"])
        return redirect(UrlRouteName.ERROR_NAME)

    def check_company_existence(self, request): 
        company_code = request.POST.get("company_code")
        print("here isthe code=", company_code, request.POST)
        if company_code is None:
            company_code = request.session.get("company_code")
        
        if company_code:
            self.company = CompanyModel.objects.filter(
                    code=company_code
            ).first()
            request.session["alias"] = self.company.alias
            return True
        
        else:
            self.company = None
            return False