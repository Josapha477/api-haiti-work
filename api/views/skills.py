from rest_framework.views import APIView
from  rest_framework import permissions, response, status
from api.models.skills import Skill
from api.serializers.skills import SkillSerializer
from django.shortcuts import get_object_or_404


class SkillsView(APIView):
    serializer_class = SkillSerializer

    def get(self, request, pk=None):
        if pk is not None:
            qs = get_object_or_404(Skill, pk=pk)
            return response.Response(
                SkillSerializer(qs).data,
                status=status.HTTP_200_OK
            )
        qs = Skill.objects.all()
        return response.Response(
            SkillSerializer(qs, many=True).data,
            status=status.HTTP_200_OK
        )
