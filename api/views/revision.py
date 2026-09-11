from django.shortcuts import get_object_or_404
from rest_framework import views, response, status, permissions
from api.serializers.revision import RevisionSerializer
from api.models.revision import Revision



class RevisionView(views.APIView):

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, contract_id):
        contract = get_object_or_404(Revision, client=request.user, contract=contract_id)
        serializer = RevisionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        revision = serializer.save(
            contract=contract,
            client=request.user
        )
        return response.Response(
            RevisionSerializer(revision).data,
            status=status.HTTP_201_CREATED
        )

    def get(self, request, contract_id, revision_id=None):
        revision = get_object_or_404(Revision, )
        return

    def delete(self):
        pass

    def put(self):
        pass