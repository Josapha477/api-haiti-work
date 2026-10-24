from django.urls import include, path
from rest_framework.routers import SimpleRouter
from .views import Me, PortfolioItemView
from rest_framework_simplejwt.views import TokenRefreshView, TokenVerifyView
from .views import (
    RegisterView, 
    LoginView, 
    FreelanceProfileView, 
    ClientProfileView, 
    PortfolioItemView,
    ProfileClientPublicView,
    ProfileFreelancePublicView,
    ForgotPasswordView,
    VerifyCodeForgotPasswordView,
    ResetPasswordView,
    ChangePasswordView
    )
from .verifymail import ResendCodeEmailView, VerifyCodeEmail, VerifycodeStatus


urlpatterns = [
    path("token/", LoginView.as_view(), name="token_obtain_pair"),
    path("token/refresh/", TokenRefreshView.as_view(), name="refresh_token"),
    path("token/verify/", TokenVerifyView.as_view(), name="token_verify"),
    path("register/", RegisterView.as_view(), name="register"),
    path("profile/freelance/", FreelanceProfileView.as_view()),
    path("profile/client/", ClientProfileView.as_view()),
    path("user/me/", Me.as_view(), name="me"),
    path("freelance/portfolio/", PortfolioItemView.as_view(), name="list_portfolio"),
    path("freelance/portfolio/<int:pk>", PortfolioItemView.as_view(), name=""),
    path("freelance/<str:freelance_id>/profile/public/", ProfileFreelancePublicView.as_view()),
    path("client/<str:client_id>/profile/public/", ProfileClientPublicView.as_view()),
    path("verify/email/", VerifyCodeEmail.as_view()),
    path("check/status/verification/email/code/", VerifycodeStatus.as_view()),
    path("resend/code/email/", ResendCodeEmailView.as_view()),
    path("forgot/password/code/", ForgotPasswordView.as_view()),
    path("forgot/password/verify/code/", VerifyCodeForgotPasswordView.as_view()),
    path("forgot/password/reset/password/", ResetPasswordView.as_view()),
    path("change/password/", ChangePasswordView.as_view())
]
