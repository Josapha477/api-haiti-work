from django.shortcuts import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import permissions, status
from .serializers import ClientProfileSerializer, FreelanceProfileSerializer, PortfolioItemSerializer, RegisterSerializer, UserSerializer, get_token_refresh
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView
from .models import ClientProfile, CustomUser, FreelanceProfile, PortfolioItem
from rest_framework.viewsets import ViewSet


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = RegisterSerializer
    
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        tokens = get_token_refresh(user)
        return Response(
            {
                "user": RegisterSerializer(user).data, **tokens,
            },
            status=status.HTTP_201_CREATED,
        )


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
      def validate(self, attrs):

        data = super().validate(attrs)
        data['user'] = { # type: ignore
	    "id": self.user.id, # type: ignore
        "username": self.user.username, # type: ignore
        "role": self.user.role  # type: ignore
   }
        return data


class LoginView(TokenObtainPairView):
      serializer_class = CustomTokenObtainPairSerializer



class ClientProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        qs = get_object_or_404(ClientProfile, user=request.user)
        return Response(
            ClientProfileSerializer(qs).data,
            status=status.HTTP_200_OK,
        )

    def patch(self, request):
        qs = get_object_or_404(ClientProfile, user=request.user)
        serializer = FreelanceProfileSerializer(qs, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    

class FreelanceProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        qs = get_object_or_404(FreelanceProfile, user=request.user)
        return Response(
            FreelanceProfileSerializer(qs, context={"request": request}).data,
            status=status.HTTP_200_OK,
        )
    
    def patch(self, request):
        qs = get_object_or_404(FreelanceProfile, user=request.user)
        serializer = FreelanceProfileSerializer(qs, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )


class PortfolioItemView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, pk=None):
        if pk is not None:
            portfolio = get_object_or_404(PortfolioItem, pk=pk, user=request.user)
        else: 
            portfolio = PortfolioItem.objects.filter(pk=pk, user=request.user)
        return Response(PortfolioItemSerializer(portfolio, many=True if not pk else False).data, status=status.HTTP_200_OK)
    

    def post(self, request):
        if request.user.role != CustomUser.Roles.FREELANCE:
            return Response({
            "detail": "Action reserver au freelance",
        }, status=status.HTTP_403_FORBIDDEN
        )
        
        serializer = PortfolioItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        portfolio = serializer.save(user=request.user)
        return Response(PortfolioItemSerializer(portfolio).data, status=status.HTTP_201_CREATED)
        
    

    def patch(self, request, portfolio_id):
       porfolio = get_object_or_404(PortfolioItem, user=request.user, portfolio_id=portfolio_id)
       serializer = PortfolioItemSerializer(porfolio, data=request.data)
       serializer.is_valid(raise_exception=True)
       porfolio_updated = serializer.save()
       return Response(
           PortfolioItemSerializer(porfolio_updated).data,
           status=status.HTTP_200_OK
       )


    def delete(self, request, portfolio_id):
        portfolio = get_object_or_404(PortfolioItem, user=request.user, pk=portfolio_id)
        portfolio.delete()
        return Response(
            {"message": f"{portfolio.title} supprimer avec sucess"},
            status=status.HTTP_204_NO_CONTENT
        )


class Me(APIView):
    
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        return Response(UserSerializer(user).data, status=status.HTTP_200_OK)
