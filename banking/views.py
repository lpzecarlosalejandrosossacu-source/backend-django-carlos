from rest_framework import viewsets, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.decorators import action
from django.db.models import Sum
from .models import Client, Account, Loan, Transaction
from .serializers import ClientSerializer, AccountSerializer, LoanSerializer, TransactionSerializer, UserSerializer

class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        user_data = request.data.get('user', None)
        if not user_data:
            return Response({'error': 'No se proporcionaron datos de usuario'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = ClientSerializer(data=user_data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class DashboardView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        try:
            client = request.user.client_profile
            accounts = client.accounts.all()
            total_balance = accounts.aggregate(Sum('balance'))['balance__sum'] or 0
            loans = client.loans.all()
            total_loans = loans.aggregate(Sum('amount'))['amount__sum'] or 0
            
            recent_transactions = Transaction.objects.filter(account__client=client).order_by('-timestamp')[:5]
            
            data = {
                'total_balance': total_balance,
                'total_loans': total_loans,
                'accounts_count': accounts.count(),
                'recent_transactions': TransactionSerializer(recent_transactions, many=True).data,
                'loans': LoanSerializer(loans, many=True).data
            }
            return Response(data)
        except Client.DoesNotExist:
            return Response({"error": "Client profile not found"}, status=status.HTTP_404_NOT_FOUND)

class AccountViewSet(viewsets.ModelViewSet):
    serializer_class = AccountSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Account.objects.filter(client__user=self.request.user)

class LoanViewSet(viewsets.ModelViewSet):
    serializer_class = LoanSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Loan.objects.filter(client__user=self.request.user)

class TransactionViewSet(viewsets.ModelViewSet):
    serializer_class = TransactionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Transaction.objects.filter(account__client__user=self.request.user)
