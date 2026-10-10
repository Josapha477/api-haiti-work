from rest_framework import views, permissions, status, response





class ContractProgressView(views.APIView):
    
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        return response.Response()
    
    
    def get(self, request):
        return
    

    def put(self, request):
        return