from rest_framework import viewsets, generics, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Application, Document
from .serializers import ApplicationSerializer
from .pdf_generator import generate_contract

class ApplicationViewSet(viewsets.ModelViewSet):
    queryset = Application.objects.all().order_by('-created_at')
    serializer_class = ApplicationSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=True, methods=['post'])
    def generate_pdf(self, request, pk=None):
        application = self.get_object()
        pdf_url = generate_contract(application)
        if pdf_url:
            return Response({'pdf_url': pdf_url})
        return Response({'error': 'PDF generation failed'}, status=400)