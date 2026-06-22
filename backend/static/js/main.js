// E-commerce with Cart Dropdown & Favorites
console.log("SHOP VERSE - Ready!");

// Cart dropdown toggle
document.addEventListener('DOMContentLoaded', function() {
  const cartLink = document.querySelector('.cart-link');
  const cartDropdown = document.getElementById('cart-dropdown');
  
  if (cartLink && cartDropdown) {
    cartLink.addEventListener('mouseenter', () => {
      cartDropdown.style.opacity = '1';
      cartDropdown.style.visibility = 'visible';
      cartDropdown.style.transform = 'translateY(0)';
    });
    
    cartLink.addEventListener('mouseleave', () => {
      setTimeout(() => {
        cartDropdown.style.opacity = '0';
        cartDropdown.style.visibility = 'hidden';
        cartDropdown.style.transform = 'translateY(-10px)';
      }, 200);
    });
  }
  
  // Add smooth animations for add to cart
  const addToCartBtns = document.querySelectorAll('.add-to-cart-btn');
  addToCartBtns.forEach(btn => {
    btn.addEventListener('click', function(e) {
      e.preventDefault();
      this.innerHTML = '✅ Added!';
      this.style.background = 'linear-gradient(45deg, #28a745, #4caf50)';
      setTimeout(() => {
        window.location.href = this.href;
      }, 800);
    });
  });
  
// Favorites toggle - Server sync
  const favoriteBtns = document.querySelectorAll('.favorite-btn');
  favoriteBtns.forEach(btn => {
    btn.addEventListener('click', function(e) {
      e.preventDefault();
      e.stopPropagation();
      const productId = this.id.replace('fav-', '');
      toggleFavorite(productId, this);
    });
  });
});

async function toggleFavorite(productId, btn) {
  try {
    const response = await fetch(`/toggle_favorite/${productId}`);
    const data = await response.json();
    
    if (data.status === 'success') {
      if (data.action === 'added') {
        btn.innerHTML = '♥';
        btn.classList.add('filled');
        btn.style.color = '#ff4444';
      } else {
        btn.innerHTML = '♡';
        btn.classList.remove('filled');
        btn.style.color = '#ffd700';
      }
      
      // Update badge
      const badge = document.querySelector('.favorites-badge');
      if (badge) {
        badge.style.transform = 'scale(1.2)';
        badge.textContent = data.count;
        setTimeout(() => badge.style.transform = '', 200);
      }
      
      // Toast notification
      showToast(data.action === 'added' ? 'Added to favorites! ⭐' : 'Removed from favorites');
    }
  } catch (error) {
    console.error('Toggle favorite failed:', error);
    showToast('Toggle failed, please try again');
  }
}

function showToast(message) {
  const toast = document.createElement('div');
  toast.style.cssText = `
    position: fixed; top: 20px; right: 20px; background: #28a745; color: white; 
    padding: 15px 20px; border-radius: 10px; z-index: 10001; transform: translateX(400px);
    transition: transform 0.3s;
  `;
  toast.textContent = message;
  document.body.appendChild(toast);
  setTimeout(() => toast.style.transform = 'translateX(0)', 100);
  setTimeout(() => {
    toast.style.transform = 'translateX(400px)';
    setTimeout(() => toast.remove(), 300);
  }, 2000);
}
