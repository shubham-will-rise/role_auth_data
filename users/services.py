from decimal import Decimal
from .models import Product, Sale


class SaleService:

    @staticmethod
    def create_sale(*, product_id, quantity, salesperson):

        product = Product.objects.get(id=product_id)

        print("INITIAL STOCK:", product.stock_quantity)

        if product.stock_quantity < quantity:
            raise ValueError("Not enough stock available")

        total_amount = Decimal(product.price) * quantity

        product.stock_quantity -= quantity

        print("UPDATED STOCK:", product.stock_quantity)

        product.save()

        print("STOCK SAVED")

        refreshed_product = Product.objects.get(id=product_id)

        print("DATABASE STOCK:", refreshed_product.stock_quantity)

        sale = Sale.objects.create(
            salesperson=salesperson,
            product=product,
            quantity=quantity,
            total_amount=total_amount
        )

        return sale