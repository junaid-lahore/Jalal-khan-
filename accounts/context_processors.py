from .models import CartItem, Favorite, SellerProfile


def cart_count(request):
    if request.user.is_authenticated:
        count = CartItem.objects.filter(user=request.user).count()
        fav_count = Favorite.objects.filter(user=request.user).count()
        try:
            SellerProfile.objects.get(user=request.user)
            is_seller = True
        except SellerProfile.DoesNotExist:
            is_seller = False
    else:
        count = 0
        fav_count = 0
        is_seller = False
    return {'cart_count': count, 'favorites_count': fav_count, 'is_seller': is_seller}
