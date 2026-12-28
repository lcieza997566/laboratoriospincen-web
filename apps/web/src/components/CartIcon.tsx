import { useState, useEffect } from 'preact/hooks';

interface CartItem {
  id: string;
  name: string;
  price: number;
  quantity: number;
  image?: string;
}

export default function CartIcon({ locale }: { locale: 'es' | 'pt' }) {
  const [count, setCount] = useState(0);
  const [total, setTotal] = useState(0);

  useEffect(() => {
    const updateCart = () => {
      const cartRaw = localStorage.getItem('diptokill-cart');
      const cart: CartItem[] = cartRaw ? JSON.parse(cartRaw) : [];
      setCount(cart.reduce((sum, item) => sum + item.quantity, 0));
      setTotal(cart.reduce((sum, item) => sum + item.price * item.quantity, 0));
    };

    // Cargar inicial
    updateCart();

    // Escuchar eventos de actualización del carrito
    const handler = (e: CustomEvent) => {
      const { cart } = e.detail;
      setCount(cart.reduce((sum: number, item: CartItem) => sum + item.quantity, 0));
      setTotal(cart.reduce((sum: number, item: CartItem) => sum + item.price * item.quantity, 0));
    };

    window.addEventListener('cart-updated', handler as EventListener);

    // También escuchar cambios en localStorage de otras pestañas
    window.addEventListener('storage', (e) => {
      if (e.key === 'diptokill-cart') {
        updateCart();
      }
    });

    return () => {
      window.removeEventListener('cart-updated', handler as EventListener);
      window.removeEventListener('storage', updateCart);
    };
  }, []);

  const t = {
    es: {
      cart: 'Carrito',
      empty: 'Carrito vacío',
      view: 'Ver carrito',
      total: 'Total',
    },
    pt: {
      cart: 'Carrinho',
      empty: 'Carrinho vazio',
      view: 'Ver carrinho',
      total: 'Total',
    },
  }[locale];

  return (
    <>
      <button
        id="cart-toggle"
        type="button"
        class="relative p-2 rounded-lg text-gray-600 hover:bg-gray-100 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary-500"
        aria-label={`${t.cart} (${count} items, $${total.toLocaleString()})`}
        aria-expanded="false"
        aria-haspopup="true"
      >
        <svg class="w-6 h-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
          <path d="M3 3h2l.4 2M7 13h10l4-8H5.4M7 13L5.4 5M7 13l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17" strokeLinecap="round" strokeLinejoin="round" />
          <circle cx="9" cy="19" r="2" strokeLinecap="round" strokeLinejoin="round" />
          <circle cx="16" cy="19" r="2" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
        {count > 0 && (
          <span class="absolute -top-1 -right-1 bg-primary-600 text-white text-xs w-5 h-5 rounded-full flex items-center justify-center font-bold">
            {count > 9 ? '9+' : count}
          </span>
        )}
      </button>

      {/* Cart dropdown - simple version */}
      <div
        id="cart-dropdown"
        class="absolute right-0 mt-2 w-64 bg-white border border-gray-200 rounded-lg shadow-lg hidden z-50"
      >
        <div class="p-4 border-b border-gray-100">
          <h3 class="text-lg font-bold text-gray-900">{t.cart}</h3>
        </div>
        <div id="cart-items" class="p-4 max-h-64 overflow-y-auto">
          {count === 0 ? (
            <p class="text-sm text-gray-500 text-center">{t.empty}</p>
          ) : (
            <>
              <div id="cart-items-list">
                <!-- Items will be injected by JS -->
              </div>
              <div class="mt-4 pt-4 border-t border-gray-100">
                <div class="flex justify-between text-sm mb-2">
                  <span class="text-gray-600">{t.total}</span>
                  <span class="font-bold text-gray-900">$ {total.toLocaleString()}</span>
                </div>
                <button
                  id="checkout-btn"
                  class="w-full btn btn-primary py-2 text-sm mt-2"
                >
                  {locale === 'es' ? 'Ir al checkout' : 'Ir para o checkout'}
                </button>
              </div>
            </>
          )}
        </div>
      </div>

      <script is:inline>
        // Toggle cart dropdown
        const toggle = document.getElementById('cart-toggle');
        const dropdown = document.getElementById('cart-dropdown');

        if (toggle && dropdown) {
          toggle.addEventListener('click', () => {
            const isHidden = dropdown.classList.contains('hidden');
            if (isHidden) {
              dropdown.classList.remove('hidden');
              renderCartItems();
            } else {
              dropdown.classList.add('hidden');
            }
          });

          // Close when clicking outside
          document.addEventListener('click', (e) => {
            if (!toggle.contains(e.target as Node) && !dropdown.contains(e.target as Node)) {
              dropdown.classList.add('hidden');
            }
          });

          // Checkout button
          const checkoutBtn = document.getElementById('checkout-btn');
          if (checkoutBtn) {
            checkoutBtn.addEventListener('click', () => {
              const cartRaw = localStorage.getItem('diptokill-cart');
              if (!cartRaw || JSON.parse(cartRaw).length === 0) return;
              window.location.href = '/ventas/#checkout';
            });
          }
        }

        function renderCartItems() {
          const container = document.getElementById('cart-items-list');
          if (!container) return;

          const cartRaw = localStorage.getItem('diptokill-cart');
          const cart: any[] = cartRaw ? JSON.parse(cartRaw) : [];

          if (cart.length === 0) {
            container.innerHTML = '<p class="text-sm text-gray-500 text-center py-4">Carrito vacío</p>';
            return;
          }

          container.innerHTML = cart.map((item: any) => `
            <div class="flex items-center gap-3 mb-3">
              <img src="${item.image || '/images/og-default.jpg'}" alt="${item.name}" class="w-12 h-12 object-cover rounded-lg">
              <div class="flex-1">
                <h4 class="text-sm font-bold text-gray-900 line-clamp-1">${item.name}</h4>
                <p class="text-xs text-gray-600">$ ${item.price.toLocaleString()} x ${item.quantity}</p>
              </div>
              <button
                class="remove-item text-red-500 hover:text-red-700 text-xs"
                data-id="${item.id}"
                title="Eliminar"
              >
                ×
              </button>
            </div>
          `).join('');

          // Add remove listeners
          container.querySelectorAll('.remove-item').forEach(btn => {
            btn.addEventListener('click', () => {
              const id = btn.getAttribute('data-id');
              const cartRaw = localStorage.getItem('diptokill-cart');
              const cart: any[] = cartRaw ? JSON.parse(cartRaw) : [];
              const filtered = cart.filter((item: any) => item.id !== id);
              localStorage.setItem('diptokill-cart', JSON.stringify(filtered));
              window.dispatchEvent(new CustomEvent('cart-updated', { detail: { cart: filtered } }));
              renderCartItems();
            });
          });
        }
      </script>
    </>
  );
}