from rest_framework import views, status, permissions, response
from api.models.category import Category
from api.serializers.category import CategorySerializer



class CategoryView(views.APIView):
    
    permission_classes = [permissions.AllowAny]
    serializer_class = CategorySerializer

    def get(self, request, contract_id=None):
        if contract_id is not None:
            qs = Category.objects.get(pk=contract_id)
            return response.Response(
               CategorySerializer(qs).data,
                status=status.HTTP_200_OK
            )
        
        qs = Category.objects.all()

        return response.Response(
            CategorySerializer(qs, many=True).data,
            status=status.HTTP_200_OK
        )


