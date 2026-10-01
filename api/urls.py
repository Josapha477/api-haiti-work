from django.urls import path
from api.views import (
    reviews,
    category,
    contract,
    delivry,
    project,
    proposals,
    proposals_negotiation,
    skills,
    litiges,
    notifications,
    marketplaces,
    message,
    payments,
    dashboards,
)


category_urls = [
    path("category/get/", category.CategoryView.as_view(), name="category"),
    path("category/get/<int:contract_id>/", category.CategoryView.as_view(), name="category_detail"),
]

contract_urls = [
    path("project/<int:project_id>/proposals/<int:proposals_id>/contract/create/", contract.ContractView.as_view()),
    path("project/<int:project_id>/contract/<int:contract_id>/update/", contract.ContractView.as_view()),
    path("project/<int:project_id>/contract/cancelled/<int:contract_id>/", contract.ContractView.as_view()),
    path("project/contract/get/", contract.ContractView.as_view()),
    path("project/contract/<int:contract_id>/get/", contract.ContractView.as_view()), 
]


delivery_urls = [
    path("contract/<int:contract_id>/delivry/create/", delivry.DeliveryView.as_view()),
    path("contract/<int:contract_id>/delivry/update/<int:delivry_id>/",  delivry.DeliveryView.as_view()),
    path("contract/<int:contract_id>/delivry/delete/<int:delivry_id>/",  delivry.DeliveryView.as_view()),
    path("contract/<int:contract_id>/delivry/get/",  delivry.DeliveryView.as_view()),
    path("contract/<int:contract_id>delivry/get/<int:delivry_id>/",  delivry.DeliveryView.as_view()),
    path("contract/<int:contract_id>/delivry/accepted/<int:delivry_id>/",  delivry.DeliveryView.as_view()),
    path("contract/<int:contract_id>/delivry/rejected/<int:delivry_id>/",  delivry.DeliveryView.as_view()),
    path("contract/<int:contract_id>/delivry/revision/requested/<int:delivry_id>/",  delivry.DeliveryView.as_view()),
]


litiges_urls = [
    path("contract/<int:contract_id>/litiges/create/", litiges.LitigeView.as_view()), # l'id du contract 
    path("contract/<int:contract_id>/litiges/update/<int:delivry_id>/", litiges.LitigeView.as_view()), # l'id du litige
    path("contract/<int:contract_id>/litiges/delete/<int:delivry_id>/", litiges.LitigeView.as_view()), # l'id du litige
]


message_urls = [
    path("contract/<int:contract_id>/message/send/", message.MessageView.as_view()),
    path("contract/<int:contract_id>/message/get/", message.MessageView.as_view()),
    path("contract/<int:contract_id>/message/update/", message.MessageView.as_view()),
]


notifications_urls = [
    path("notifications/get/", notifications.NotificationView.as_view()),
    path("notifications/get/<int:notification_id>/", notifications.NotificationView.as_view())
]


payments_urls = [
    path("contract/<int:contract_id>/client/payment/create/", payments.PaymentView.as_view()),
    path("contract/<int:contract_id>/client/payment/history/", payments.PaymentView.as_view()),
    path("contract/<int:contract_id>/client/paymeny/update//<int:payment_id>/", payments.PaymentView.as_view())
]


project_urls = [
    path("project/client/create/", project.MyProjectView.as_view()),
    path("project/client/update/<int:project_id>/", project.MyProjectView.as_view()),
    path("project/client/get/", project.MyProjectView.as_view()),
    path("project/client/get/<int:project_id>/", project.MyProjectView.as_view()),
    path("project/client/delete/<int:project_id>/", project.MyProjectView.as_view()),
    path("project/client/<int:project_id>/proposals/get/", project.MyProjectProposalsView.as_view()),
    path("project/client/<int:project_id>/proposals/<int:proposals_id>/get/", project.MyProjectProposalsView.as_view()),
]


proposals_negotiation_urls = [
    path("project/<int:project_id>/proposals/<int:proposals_id>/negociation/create/", proposals_negotiation.ProposalsNegotiationView.as_view()),
    path("project/<int:project_id>/proposals/<int:proposals_id>/negociation/update/<int:proposals_negociation_id>/", proposals_negotiation.ProposalsNegotiationView.as_view()),
    path("project/<int:project_id>/proposals/<int:proposals_id>/negociation/delete/<int:proposals_negociation_id>/", proposals_negotiation.ProposalsNegotiationView.as_view()),
    path("project/<int:project_id>/proposals/<int:proposals_id>/negociation/get/", proposals_negotiation.ProposalsNegotiationView.as_view()),
    path("project/<int:project_id>/proposals/<int:proposals_id>/negociation/<int:proposals_negociation_id>/get/", proposals_negotiation.ProposalsNegotiationView.as_view()),
    path("project/proposals/negociation/get/", proposals_negotiation.ProposalsNegotiationView.as_view()),
]   


proposals_urls = [
    path("project/<int:project_id>/proposals/freelance/create/", proposals.ProposalsView.as_view()),
    path("project/<int:project_id>/proposals/<int:proposals_id>/freelance/update/", proposals.ProposalsView.as_view()),
    path("project/<int:project_id>/proposals/<int:proposals_id>/freelance/delete/", proposals.ProposalsView.as_view()),
    path("freelance/proposals/get/", proposals.ProposalsView.as_view()),
    path("freelance/proposals/get/<int:proposals_id>/", proposals.ProposalsView.as_view()),
]


reviews_urls = [
   path("contract/<int:contract_id>/review/create/", reviews.ReviewView.as_view()),
   path("contract/<int:contract_id>/review/<int:review_id>/update/", reviews.ReviewView.as_view()),
   path("reviews/get/", reviews.ReviewView.as_view()),
   path("review/<int:review_id>/get/", reviews.ReviewView.as_view()),
]

marketplaces_urls = [
    path("marketplace/project/get/", marketplaces.ProjectListView.as_view()),
    path("marketplace/project/<int:project_id>/get/", marketplaces.ProjectListView.as_view()),
]


dashboards_urls = [
    path("dashboard/client/stats/", dashboards.DashboardClientView.as_view()),
    path("dashboard/freelance/stats/", dashboards.DashboardFreelanceView.as_view())
]

skills_urls = [
    path("skills/get/", skills.SkillsView.as_view()),
    path("skills/get/<int:pk>/", skills.SkillsView.as_view()),
]

urlpatterns = (
    category_urls +
    dashboards_urls + 
    delivery_urls + 
    litiges_urls + 
    marketplaces_urls + 
    message_urls + 
    notifications_urls + 
    project_urls + 
    proposals_urls + 
    payments_urls + 
    proposals_negotiation_urls + 
    reviews_urls + 
    skills_urls +
    contract_urls
)
