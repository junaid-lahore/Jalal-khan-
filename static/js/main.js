// GlobalMart JavaScript Functionality

// Theme data for banner slider
const bannerThemes = {
    gradient: {
        name: "Gradient",
        banners: [
            {
                title: "Mega Electronics Sale",
                subtitle: "Up to 70% OFF",
                description: "Latest smartphones, laptops, and gadgets at unbeatable prices",
                image: "https://images.unsplash.com/photo-1518707606381-bb3a73b3b1b6?w=800&h=500&fit=crop&auto=format",
                gradient: "linear-gradient(to right, #2563eb, #9333ea, #ec4899)",
                cta: "Shop Electronics",
                badge: "Limited Time"
            },
            {
                title: "Fashion Week Special",
                subtitle: "Buy 2 Get 1 FREE",
                description: "Trendy clothing, shoes, and accessories for all seasons",
                image: "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=800&h=500&fit=crop&auto=format",
                gradient: "linear-gradient(to right, #ec4899, #f97316, #eab308)",
                cta: "Explore Fashion",
                badge: "New Collection"
            },
            {
                title: "Home & Living Essentials",
                subtitle: "Transform Your Space",
                description: "Beautiful furniture, decor, and home appliances",
                image: "https://images.unsplash.com/photo-1555041469-a586c61ea9bc?w=800&h=500&fit=crop&auto=format",
                gradient: "linear-gradient(to right, #059669, #0891b2, #2563eb)",
                cta: "Shop Home",
                badge: "Best Sellers"
            }
        ]
    },
    dark: {
        name: "Dark Mode",
        banners: [
            {
                title: "Midnight Tech Sale",
                subtitle: "Premium Electronics",
                description: "Exclusive deals on high-end technology and gadgets",
                image: "https://images.unsplash.com/photo-1542831371-29b0f74f9713?w=800&h=500&fit=crop&auto=format",
                gradient: "linear-gradient(to right, #1e293b, #475569)",
                cta: "Shop Now",
                badge: "Exclusive"
            },
            {
                title: "Dark Fashion Collection",
                subtitle: "Sophisticated Style",
                description: "Elegant and timeless fashion pieces for every occasion",
                image: "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?w=800&h=500&fit=crop&auto=format",
                gradient: "linear-gradient(to right, #111827, #000000)",
                cta: "Explore",
                badge: "Premium"
            },
            {
                title: "Luxury Watches",
                subtitle: "Timeless Elegance",
                description: "Premium timepieces for the discerning collector",
                image: "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=800&h=500&fit=crop&auto=format",
                gradient: "linear-gradient(to right, #1f2937, #111827)",
                cta: "View Collection",
                badge: "Luxury"
            }
        ]
    },
    light: {
        name: "Light Mode",
        banners: [
            {
                title: "Bright Summer Sale",
                subtitle: "Fresh & Clean",
                description: "Light and airy products for a refreshing lifestyle",
                image: "https://images.unsplash.com/photo-1556228453-efd6c1ff04f6?w=800&h=500&fit=crop&auto=format",
                gradient: "linear-gradient(to right, #ffffff, #f1f5f9)",
                cta: "Shop Light",
                badge: "Summer Special",
                textColor: "text-dark"
            },
            {
                title: "Minimalist Home",
                subtitle: "Simple Elegance",
                description: "Clean lines and minimal design for modern living",
                image: "https://images.unsplash.com/photo-1616486338812-3dadae4b4ace?w=800&h=500&fit=crop&auto=format",
                gradient: "linear-gradient(to right, #f8fafc, #ffffff)",
                cta: "Discover",
                badge: "Trending",
                textColor: "text-dark"
            },
            {
                title: "Wellness & Beauty",
                subtitle: "Natural Glow",
                description: "Organic skincare and beauty products for radiant skin",
                image: "https://images.unsplash.com/photo-1560750588-73207b1ef5b8?w=800&h=500&fit=crop&auto=format",
                gradient: "linear-gradient(to right, #fce7f3, #fdf2f8)",
                cta: "Shop Beauty",
                badge: "Natural",
                textColor: "text-dark"
            }
        ]
    },
    vibrant: {
        name: "Vibrant",
        banners: [
            {
                title: "Color Pop Festival",
                subtitle: "Bold & Beautiful",
                description: "Vibrant products that make a statement",
                image: "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=800&h=500&fit=crop&auto=format",
                gradient: "linear-gradient(to right, #eab308, #dc2626, #ec4899)",
                cta: "Get Colorful",
                badge: "Festival Special"
            },
            {
                title: "Rainbow Collection",
                subtitle: "Express Yourself",
                description: "Colorful fashion and accessories for every personality",
                image: "https://images.unsplash.com/photo-1596470962171-d862b8b5a6dd?w=800&h=500&fit=crop&auto=format",
                gradient: "linear-gradient(to right, #9333ea, #ec4899, #dc2626)",
                cta: "Shop Colors",
                badge: "Artist Edition"
            },
            {
                title: "Neon Nights",
                subtitle: "Glow Up",
                description: "Electric fashion and accessories that light up the night",
                image: "https://images.unsplash.com/photo-1509909756405-be0199881695?w=800&h=500&fit=crop&auto=format",
                gradient: "linear-gradient(to right, #06b6d4, #9333ea, #2563eb)",
                cta: "Shop Neon",
                badge: "Night Edition"
            }
        ]
    }
};

// Global state
let currentTheme = 'dark';
let currentSlide = 0;
let cartItems = 0;

// Initialize app
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
    initializeBannerSlider();
    initializeThemeSelector();
    initializeSearch();
    updateCartCount();
    initializeProductCards();
});

function initializeApp() {
    // Add fade-in animation to main content
    document.body.classList.add('animate-fade-in');

    // Initialize tooltips if Bootstrap tooltips are used
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

function initializeBannerSlider() {
    const carousel = document.getElementById('bannerCarousel');
    if (!carousel) return;

    // Auto-play carousel
    setInterval(() => {
        const nextButton = carousel.querySelector('.carousel-control-next');
        if (nextButton) {
            nextButton.click();
        }
    }, 5000);

    // Update theme display
    updateBannerTheme(currentTheme);
}

function initializeThemeSelector() {
    const themeButtons = document.querySelectorAll('[data-theme]');

    themeButtons.forEach(button => {
        button.addEventListener('click', function() {
            const theme = this.getAttribute('data-theme');
            changeTheme(theme);

            // Update active button
            themeButtons.forEach(btn => btn.classList.remove('btn-light', 'active'));
            themeButtons.forEach(btn => btn.classList.add('btn-outline-light'));
            this.classList.remove('btn-outline-light');
            this.classList.add('btn-light', 'active');
        });
    });
}

function changeTheme(theme) {
    currentTheme = theme;
    updateBannerTheme(theme);
}

function updateBannerTheme(theme) {
    const carouselContent = document.getElementById('carouselContent');
    if (!carouselContent || !bannerThemes[theme]) return;

    const banners = bannerThemes[theme].banners;
    let slidesHTML = '';

    banners.forEach((banner, index) => {
        const isActive = index === 0 ? 'active' : '';
        const textColor = banner.textColor || 'text-white';
        const overlayClass = theme === 'light' ? 'bg-white-50' : 'bg-black-40';

        slidesHTML += `
            <div class="carousel-item ${isActive}">
                <div class="banner-slide ${theme}-theme" style="background: ${banner.gradient};">
                    <img src="${banner.image}" class="banner-bg-image" alt="${banner.title}">
                    <div class="banner-overlay ${overlayClass}"></div>
                    <div class="container h-100 d-flex align-items-center">
                        <div class="row w-100 align-items-center">
                            <div class="col-lg-6 ${textColor}">
                                <span class="badge bg-primary mb-3">${banner.badge}</span>
                                <h1 class="display-5 fw-bold mb-3">${banner.title}</h1>
                                <p class="h4 mb-3 ${textColor === 'text-white' ? 'text-white-50' : 'text-muted'}">${banner.subtitle}</p>
                                <p class="lead mb-4 ${textColor === 'text-white' ? 'text-white-50' : 'text-muted'}">${banner.description}</p>
                                <a href="deals.html" class="btn ${textColor === 'text-white' ? 'btn-light' : 'btn-primary'} btn-lg">
                                    ${banner.cta} <i class="bi bi-arrow-right"></i>
                                </a>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        `;
    });

    carouselContent.innerHTML = slidesHTML;

    // Update indicators
    const indicatorsContainer = document.querySelector('.carousel-indicators');
    if (indicatorsContainer) {
        let indicatorsHTML = '';
        banners.forEach((_, index) => {
            const isActive = index === 0 ? 'active' : '';
            indicatorsHTML += `
                <button type="button" data-bs-target="#bannerCarousel" data-bs-slide-to="${index}" class="${isActive}"></button>
            `;
        });
        indicatorsContainer.innerHTML = indicatorsHTML;
    }
}

function initializeSearch() {
    const searchInput = document.getElementById('searchInput');
    const searchBtn = document.getElementById('searchBtn');

    if (searchBtn) {
        searchBtn.addEventListener('click', function() {
            performSearch();
        });
    }

    if (searchInput) {
        searchInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                performSearch();
            }
        });
    }
}

function performSearch() {
    const searchInput = document.getElementById('searchInput');
    const query = searchInput ? searchInput.value.trim() : '';

    if (query) {
        // Redirect to shopping page with search query
        window.location.href = `shopping.html?q=${encodeURIComponent(query)}`;
    }
}

function updateCartCount() {
    const cartCountElement = document.getElementById('cartCount');
    if (cartCountElement && cartItems > 0) {
        cartCountElement.textContent = cartItems;
    }
}

function getCookie(name) {
    const value = `; ${document.cookie}`;
    const parts = value.split(`; ${name}=`);
    if (parts.length === 2) return parts.pop().split(';').shift();
}

function addToCart(productId, quantity = 1) {
    const csrfToken = getCookie('csrftoken');
    fetch(`/add-to-cart/${productId}/`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-Requested-With': 'XMLHttpRequest',
            'X-CSRFToken': csrfToken || ''
        },
        body: JSON.stringify({ quantity })
    })
    .then(res => res.ok ? res.json() : Promise.reject(res))
    .then(data => {
        if (data && data.success) {
            const cartCountElement = document.getElementById('cartCount');
            if (cartCountElement && typeof data.cart_count !== 'undefined') {
                cartCountElement.textContent = data.cart_count;
            }
            showNotification('Item added to cart!', 'success');
        }
    })
    .catch(() => {
        showNotification('Failed to add to cart. Please login and try again.', 'error');
    });
}

function addToWishlist() {
    showNotification('Item added to wishlist!', 'info');
}

function showNotification(message, type = 'info') {
    // Create toast notification
    const toastContainer = document.getElementById('toastContainer') || createToastContainer();

    const toastHTML = `
        <div class="toast align-items-center text-white bg-${type === 'success' ? 'success' : type === 'error' ? 'danger' : 'primary'} border-0" role="alert">
            <div class="d-flex">
                <div class="toast-body">
                    ${message}
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        </div>
    `;

    toastContainer.insertAdjacentHTML('beforeend', toastHTML);

    // Initialize and show toast
    const toastElement = toastContainer.lastElementChild;
    const toast = new bootstrap.Toast(toastElement);
    toast.show();

    // Remove toast element after it's hidden
    toastElement.addEventListener('hidden.bs.toast', function() {
        toastElement.remove();
    });
}

function createToastContainer() {
    const container = document.createElement('div');
    container.id = 'toastContainer';
    container.className = 'toast-container position-fixed top-0 end-0 p-3';
    container.style.zIndex = '1055';
    document.body.appendChild(container);
    return container;
}

// Utility functions
function formatPrice(price, currency = 'USD') {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: currency
    }).format(price);
}

function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

function initializeProductCards() {
    // Make product cards clickable (but not the buttons inside them)
    const productCards = document.querySelectorAll('.card');
    productCards.forEach(card => {
        // Only apply to product cards (those with product images)
        const hasProductImage = card.querySelector('.card-img-top');
        if (hasProductImage) {
            card.style.cursor = 'pointer';
            card.addEventListener('click', function(e) {
                // Don't trigger if clicking on buttons or links
                if (e.target.tagName === 'BUTTON' || e.target.tagName === 'A' || e.target.closest('button') || e.target.closest('a')) {
                    return;
                }
                window.location.href = 'product-detail.html';
            });
        }
    });
}

// Export functions for global use
window.GlobalMart = {
    addToCart,
    addToWishlist,
    changeTheme,
    performSearch,
    showNotification,
    formatPrice
};
