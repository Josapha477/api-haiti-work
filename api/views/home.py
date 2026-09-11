from rest_framework import response, permissions
from rest_framework.views import APIView


class Home(APIView):

     permissions_class = [permissions.IsAuthenticated]

     def get(self):
       return response.Response({
        "message": "set de page home are ready !"
   })
