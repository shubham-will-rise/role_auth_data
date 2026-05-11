from django.urls import path

from .views import (LowStockProductsView, MonthlyRevenueView, ProductCreateView, ProductListView,
                    ProductPerformanceView, SaleCreateView, SalesByEmployeeView, TotalRevenueView, 
                    UserCreativeView, LoginView, LogoutView,UpdateStockView)

urlpatterns = [
    path('create/', UserCreativeView.as_view()),
    path('login/', LoginView.as_view()),
    path('logout/', LogoutView.as_view()),
    path('products/create/', ProductCreateView.as_view()),
    path('products/', ProductListView.as_view()),
    path('sales/create/', SaleCreateView.as_view()),
    path('analytics/revenue/', TotalRevenueView.as_view()),
    path('analytics/sales-by-employee/', SalesByEmployeeView.as_view()),
    path('analytics/product-performance/', ProductPerformanceView.as_view()),
    path('analytics/monthly-revenue/', MonthlyRevenueView.as_view()),
    path('analytics/low-stock/', LowStockProductsView.as_view()),
    path('products/<int:product_id>/update-stock/',UpdateStockView.as_view()),
]