from .models import CartItem, Favorite


def cart_count(request):
    if request.user.is_authenticated:
        count = CartItem.objects.filter(user=request.user).count()
        fav_count = Favorite.objects.filter(user=request.user).count()
    else:
        count = 0
        fav_count = 0
    return {'cart_count': count, 'favorites_count': fav_count}
