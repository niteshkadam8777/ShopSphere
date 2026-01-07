
from django.urls import path
from .import views

urlpatterns=[
    path('',views.home,name='home'),
    path('add_products',views.add_products,name='add_products'),
    path('cart',views.cart,name='cart'),
    path('addtocart/<int:pk>',views.addtocart,name='addtocart'),

    path('product_details/<int:pk>',views.product_details,name='product_details'),

    path('checkout',views.checkout,name='checkout'),
    
    #add new line
    path('place_order',views.place_order,name='place_order'),
    path('order_success',views.order_success,name='order_success'),

    #new add
    path('inc_quantity/<int:pk>', views.inc_quantity, name='inc_quantity'),
    path('dec_quantity/<int:pk>', views.dec_quantity, name='dec_quantity'),


    #new add
    path('remove_from_cart/<int:pk>', views.remove_from_cart, name='remove_from_cart'), 

    
]