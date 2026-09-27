from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from  rest_framework import permissions, response, status
from api.models.project import Project
from django.db.models import Q
from api.serializers.marketplace import MarketplaceProjectSerializer, MarketplaceProjectsSerializerDetail
from api.paginations.panination import SimplePagination
from django.db import connection, reset_queries

class ProjectListView(APIView):

    permission_classes = [permissions.AllowAny]

    def get(self, request, project_id=None):
        if project_id is not None:
            project = get_object_or_404(
                Project.objects.select_related("client", "category", "client__client_profile").prefetch_related("skills"), 
                pk=project_id, 
                status=Project.Status.OPEN
                )
            context = {
                "request": request,
            }
            serializer =  MarketplaceProjectsSerializerDetail(project, context=context).data
            print(len(connection.queries))
            return response.Response(
                serializer,
                status=status.HTTP_200_OK
            )
        

        projects = Project.objects.filter(
            status=Project.Status.OPEN).prefetch_related("skills")
        
        paginator = SimplePagination()
        paginated_project = paginator.paginate_queryset(projects, request)

        if paginated_project is not None:
            serializer = MarketplaceProjectSerializer(projects, many=True).data
            return paginator.get_paginated_response(serializer)
        
        serializer = MarketplaceProjectSerializer(projects, many=True)
        print(len(connection.queries))
        return response.Response(
            serializer.data,
            status=status.HTTP_200_OK
        )
    