from django.shortcuts import redirect, render
from .models import ProductsModel,Category,CartModel
from django.db.models import Q
# Create your views here.
from django.shortcuts import get_object_or_404,redirect#new add


def cart_count(request):
    #return CartModel.objects.filter(host=request.user).count()
    if request.user.is_authenticated:

        count = CartModel.objects.filter(host=request.user).count()
        return count
    else:
        return 0


def home(request):
    trend=False
    offer=False

    if 'q' in request.GET:
        q=request.GET['q']
        try: 
            category=Category.objects.get(category_name__icontains=q)
            all_products=ProductsModel.objects.filter(products_category=category)
        except:
            all_products=ProductsModel.objects.filter(
                Q(products_name__icontains=q)|
                Q(products_desc__icontains=q)|
                Q(products_price__icontains=q)
                )
        
    elif 'category_nav' in request.GET:
        category_nav=request.GET['category_nav']
        category=Category.objects.get(category_name=category_nav)
        all_products=ProductsModel.objects.filter(products_category=category)

    elif 'trending' in request.GET:
        all_products=ProductsModel.objects.filter(trending=True)
        trend=True
    elif 'offer' in request.GET:
        all_products=ProductsModel.objects.filter(offer=True)
        offer=True
    else:
        all_products=ProductsModel.objects.all()

    all_categories=Category.objects.all()
    

    context={'all_products':all_products,'all_categories':all_categories,'trend':trend,'offer':offer,'cart_count':cart_count(request)}
    return render(request,'home.html',context)



def cart(request):
    cartProducts=CartModel.objects.filter(host=request.user)
    TA=0
    for i in cartProducts:
        TA+=i.totalprice

    return render(request,'cart.html',{'cartproducts':cartProducts,'TA':TA,'cart':True,'cart_count':cart_count(request)})


def addtocart(request,pk):
    pro=ProductsModel.objects.get(id=pk)

    try:
        c=CartModel.objects.get(Q(products_name=pro.products_name)&Q(host=request.user))
        c.quantity+=1
        c.totalprice+=pro.products_price
        c.save()
        return redirect('cart')

    except: 
        CartModel.objects.create(
                products_name=pro.products_name,
                products_desc=pro.products_desc,
                products_price=pro.products_price,
                    product_category=pro.products_category,
                    quantity=1,
                    totalprice=pro.products_price,
                    host=request.user
        )
        return redirect('cart')





def add_products(request):
  
    if request.method=='POST':
        products_category=request.POST['category']
        Product_name=request.POST.get('product_name')
        Product_desc=request.POST['product_desc']
        Product_price=request.POST['product_price']
        Product_image=request.FILES.get('product_image','Default.jpg')
        print(products_category,Product_name,Product_desc,Product_price,Product_image) 

        category_instance=Category.objects.get(category_name=products_category)      

        ProductsModel.objects.create(
            products_category=category_instance,
            products_name=Product_name,
            products_desc=Product_desc,
            products_price=Product_price,
            products_image=Product_image
        )

        return redirect('home')
    
    all_categories=Category.objects.all()


    return render(request,'add_products.html',{'all_categories':all_categories})


def inc_quantity(request, pk):#new add
    cart_item = get_object_or_404(CartModel, id=pk, host=request.user)
    product_price = cart_item.products_price

    cart_item.quantity += 1
    cart_item.totalprice = cart_item.quantity * product_price
    cart_item.save()
    return redirect('cart')

def dec_quantity(request, pk):#new add
    cart_item = get_object_or_404(CartModel, id=pk, host=request.user)
    product_price = cart_item.products_price

    if cart_item.quantity > 1:
        cart_item.quantity -= 1
        cart_item.totalprice = cart_item.quantity * product_price
        cart_item.save()
    else:  
        pass
    return redirect('cart')

def remove_from_cart(request, pk):
    cart_item = get_object_or_404(CartModel, id=pk, host=request.user)
    cart_item.delete()
    return redirect('cart')


def product_details(request, pk):
    """
    Fetches product details using try...except instead of get_object_or_404.
    Redirects to 'home' if the product is not found.
    """
    try:
        # Attempt to retrieve the product by its primary key (pk)
        product = ProductsModel.objects.get(id=pk)
        
        context = {
            'product': product,
            'cart_count': cart_count(request) 
        }
        
        # Render the product details page if found
        return render(request, 'product_details.html', context)
        
    except ProductsModel.DoesNotExist:
        # If no product is found with that ID, redirect the user back to the home page
        return redirect('home')
    


def checkout(request):
    cartproducts = CartModel.objects.filter(host=request.user)
    TA = sum(item.totalprice for item in cartproducts) 
    
    payment_pending = False # Initialize flag

    if request.method == "POST":
        if not cartproducts:
            return redirect('home')
            
        # 1. Retrieve data from the POST request
        address_line1 = request.POST.get('address_line1')
        city = request.POST.get('city')
        zipcode = request.POST.get('zipcode')
        payment_method = request.POST.get('payment_method')
        
        # 2. Basic validation
        if not all([address_line1, city, zipcode, payment_method]):
            print("Checkout form validation failed: Missing fields.")
            return redirect('cart') 
            
        # 3. Store ALL confirmed order data in the session
        request.session['order_data'] = {
            'address_line1': address_line1,
            'city': city,
            'zipcode': zipcode,
            'payment_method': payment_method,
            'total_amount': TA
        }
        
        # 4. Check Payment Method
        if payment_method == 'COD':
            # For COD, immediately finalize the order
            return redirect('place_order')
        
        elif payment_method == 'Online_Simulated':
            # For Online, set a flag and re-render the page to show the simulated gateway link
            payment_pending = True 
            
    # This part runs for the initial GET request AND when a POST request for Online payment returns here
    context = {
        'cartproducts': cartproducts,
        'TA': TA,
        'cart_count': cart_count(request),
        'payment_pending': payment_pending # Pass the flag to the template
    }
    
    return render(request, 'checkout.html', context)



#newly added

def place_order(request):

    """
    Simulates placing the order:
    1. Checks if the user is authenticated.
    2. Clears the user's cart (essential step for order completion).
    3. Redirects to a success page.
    """
    if request.user.is_authenticated:
        # Step 1: Clear the user's cart (or move items to an Order/OrderDetail model)
        # For simplicity, we are deleting the cart items associated with the user.
        CartModel.objects.filter(host=request.user).delete()
        
        # Step 2: Redirect to an order success page
        return redirect('order_success')
        
    else:
        # Handle case where unauthenticated user somehow reaches this page
        return redirect('login') 

def order_success(request):
    """
    Renders a simple order success page.
    """
    context = {
        'cart_count': cart_count(request)
    }
    return render(request, 'order_success.html', context)
