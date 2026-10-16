from rest_framework import permissions, views, status, response
from api.models.reviews import Review
from api.serializers.reviews import ReviewSerializer
from django.shortcuts import get_object_or_404
from api.models.contract import Contract
from account.models import CustomUser


class ReviewView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = ReviewSerializer

    def post(self, request, contract_id):

        is_freelance = request.user.role == CustomUser.Roles.FREELANCE
        contract_search = get_object_or_404(Contract, pk=contract_id)

        if is_freelance and contract_search.freelance != request.user:
            return response.Response({
            "detail": "Non autoriser",
            "status": status.HTTP_401_UNAUTHORIZED
        })

        if not is_freelance and contract_search.client != request.user:
            return response.Response({
            "detail": "Non autoriser",
            "status": status.HTTP_401_UNAUTHORIZED
        })
            
        serializer = ReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        avis = serializer.save(
                author=request.user,
                recipient=contract_search.client if is_freelance else contract_search.freelance,
                contract=contract_search
            )
        return response.Response(
                ReviewSerializer(avis).data,
                status=status.HTTP_201_CREATED
            )
    
        

    def get(self, request, review_id=None):
        if review_id is not None:
            review = get_object_or_404(Review, recipient=request.user, pk=review_id)
            return response.Response(
               ReviewSerializer(review).data,
                status=status.HTTP_200_OK
            )
        reviews = Review.objects.filter(recipient=request.user).select_related("recipient", "author")
        return response.Response(ReviewSerializer(reviews, many=True).data, status=status.HTTP_200_OK) 
        