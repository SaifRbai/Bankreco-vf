from rest_framework import views, generics, permissions, status
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django.shortcuts import get_object_or_404
from django.utils import timezone
from .models import Recommendation, ClientSegment
from .serializers import RecommendationSerializer, ClientSegmentSerializer, FeedbackSerializer
from apps.accounts.utils import send_recommendation_feedback_email

class RecommendationPagination(PageNumberPagination):
    page_size = 20

class RecommendationListView(generics.ListAPIView):
    serializer_class = RecommendationSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = RecommendationPagination

    def get_queryset(self):
        if not hasattr(self.request.user, 'client_profile'):
            return Recommendation.objects.none()
        
        client = self.request.user.client_profile
        queryset = Recommendation.objects.filter(client=client).select_related('product')
        
        statut = self.request.query_params.get('statut')
        if statut:
            queryset = queryset.filter(statut=statut)
            
        return queryset.order_by('-score_relevance')

class RecommendationDetailView(generics.RetrieveAPIView):
    serializer_class = RecommendationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if not hasattr(self.request.user, 'client_profile'):
            return Recommendation.objects.none()
        client = self.request.user.client_profile
        return Recommendation.objects.filter(client=client).select_related('product')

class ClientSegmentMeView(generics.RetrieveAPIView):
    serializer_class = ClientSegmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        if not hasattr(self.request.user, 'client_profile'):
            return None
        
        profile = getattr(self.request.user.client_profile, 'financial_profile', None)
        if not profile or not profile.segment:
            return None
            
        return profile.segment

    def retrieve(self, request, *args, **kwargs):
        obj = self.get_object()
        if obj is None:
            return Response({"detail": "Segment introuvable."}, status=status.HTTP_404_NOT_FOUND)
        serializer = self.get_serializer(obj)
        return Response(serializer.data)

class RecommendationFeedbackView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        if not hasattr(request.user, 'client_profile'):
            return Response({"detail": "Accès réservé aux clients."}, status=status.HTTP_403_FORBIDDEN)
            
        client = request.user.client_profile
        recommendation = get_object_or_404(Recommendation, pk=pk, client=client)
        
        # Vérification statut en attente
        if recommendation.statut != 'pending':
            return Response({"detail": "Cette recommandation a déjà été traitée."}, status=status.HTTP_409_CONFLICT)
        
        serializer = FeedbackSerializer(data=request.data)
        if serializer.is_valid():
            action = serializer.validated_data['action']
            comment = serializer.validated_data.get('comment', '')
            
            recommendation.statut = 'accepted' if action == 'accept' else 'rejected'
            recommendation.feedback_comment = comment
            recommendation.date_feedback = timezone.now()
            recommendation.save()

            send_recommendation_feedback_email(recommendation)

            return Response({
                "id": recommendation.id,
                "statut": recommendation.statut,
                "date_feedback": recommendation.date_feedback
            }, status=status.HTTP_200_OK)
            
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
