from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from django.contrib.auth import authenticate, login, logout
from django.db.models import Sum, Count
from django.utils.timezone import now

from users.services import SaleService

from .models import User, Product, Sale

from .serializers import (
    ProductSerializer,
    UserSerializer,
    SaleSerializer
)

from .permissions import (
    IsAdminUserRole,
    IsSalesUserRole,
    IsAdminOrSales
)


class UserCreativeView(APIView):

    permission_classes = [IsAdminUserRole]

    def post(self, request):

        serializer = UserSerializer(data=request.data)

        if serializer.is_valid():

            serializer.save()

            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


class LoginView(APIView):

    permission_classes = []

    def post(self, request):

        username = request.data.get('username')
        password = request.data.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            return Response(
                {'message': 'Login successful'},
                status=status.HTTP_200_OK
            )

        return Response(
            {'message': 'Invalid credentials'},
            status=status.HTTP_401_UNAUTHORIZED
        )


class LogoutView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        logout(request)

        return Response(
            {'message': 'Logout successful'},
            status=status.HTTP_200_OK
        )


class ProductCreateView(APIView):

    permission_classes = [IsAdminUserRole]

    def post(self, request):

        serializer = ProductSerializer(data=request.data)

        if serializer.is_valid():

            serializer.save()

            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


class ProductListView(APIView):

    permission_classes = [IsAdminOrSales]

    def get(self, request):

        products = Product.objects.all()

        serializer = ProductSerializer(
            products,
            many=True
        )

        return Response(serializer.data)


class SaleCreateView(APIView):

    permission_classes = [IsAdminOrSales]
    

    def post(self, request):
        print(request.user)
        print(request.user.is_authenticated)
        product_id = request.data.get('product')
        quantity = int(request.data.get('quantity'))

        try:

            sale = SaleService.create_sale(
                product_id=product_id,
                quantity=quantity,
                salesperson=request.user
            )

            serializer = SaleSerializer(sale)

            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )

        except ValueError as e:

            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class TotalRevenueView(APIView):

    permission_classes = [IsAdminUserRole]

    def get(self, request):

        total = Sale.objects.aggregate(
            total_revenue=Sum('total_amount')
        )

        return Response(total)


class SalesByEmployeeView(APIView):

    permission_classes = [IsAdminUserRole]

    def get(self, request):

        sales = (
            Sale.objects
            .values('salesperson__username')
            .annotate(
                total_sales=Sum('total_amount'),
                total_orders=Count('id')
            )
            .order_by('-total_sales')
        )

        return Response(sales)


class ProductPerformanceView(APIView):

    permission_classes = [IsAdminUserRole]

    def get(self, request):

        products = (
            Sale.objects
            .values('product__name')
            .annotate(
                total_quantity=Sum('quantity'),
                revenue=Sum('total_amount')
            )
            .order_by('-total_quantity')
        )

        return Response(products)


class MonthlyRevenueView(APIView):

    permission_classes = [IsAdminUserRole]

    def get(self, request):

        current_month = now().month
        current_year = now().year

        total = (
            Sale.objects
            .filter(
                created_at__month=current_month,
                created_at__year=current_year
            )
            .aggregate(
                revenue=Sum('total_amount')
            )
        )

        return Response(total)


class LowStockProductsView(APIView):

    permission_classes = [IsAdminUserRole]

    def get(self, request):

        products = Product.objects.filter(
            stock_quantity__lt=10
        )

        serializer = ProductSerializer(
            products,
            many=True
        )

        return Response(serializer.data)


class MySalesView(APIView):

    permission_classes = [IsAdminOrSales]

    def get(self, request):

        sales = Sale.objects.filter(
            salesperson=request.user
        )

        serializer = SaleSerializer(
            sales,
            many=True
        )

        return Response(serializer.data)
    
class UpdateStockView(APIView):

    permission_classes = [IsAdminUserRole]

    def patch(self, request, product_id):

        try:

            product = Product.objects.get(id=product_id)

        except Product.DoesNotExist:

            return Response(
                {'error': 'Product not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        stock = request.data.get('stock_quantity')

        if stock is None:

            return Response(
                {'error': 'stock_quantity is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        product.stock_quantity = int(stock)

        product.save()

        serializer = ProductSerializer(product)

        return Response(serializer.data)