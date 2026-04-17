import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { 
  ShoppingBag, 
  Package, 
  Plus, 
  Search, 
  Bell, 
  TrendingUp, 
  Clock, 
  CheckCircle2, 
  XCircle,
  AlertCircle
} from 'lucide-react';

const API_BASE = '/api';

function App() {
  const [products, setProducts] = useState([]);
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('products');
  const [showOrderModal, setShowOrderModal] = useState(null);
  const [showProductModal, setShowProductModal] = useState(false);
  
  // Forms
  const [orderForm, setOrderForm] = useState({ quantity: 1, customer_email: '' });
  const [productForm, setProductForm] = useState({ name: '', price: '', stock: 0 });
  const [message, setMessage] = useState(null);

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 10000); // Polling every 10s
    return () => clearInterval(interval);
  }, []);

  const fetchData = async () => {
    try {
      const [prodRes, ordRes] = await Promise.all([
        axios.get(`${API_BASE}/products`),
        axios.get(`${API_BASE}/orders`)
      ]);
      setProducts(prodRes.data);
      setOrders(ordRes.data.sort((a, b) => new Date(b.created_at) - new Date(a.created_at)));
      setLoading(false);
    } catch (err) {
      console.error("Error fetching data:", err);
      setLoading(false);
    }
  };

  const handleCreateOrder = async (e) => {
    e.preventDefault();
    try {
      await axios.post(`${API_BASE}/orders`, {
        product_id: showOrderModal.id,
        quantity: parseInt(orderForm.quantity),
        customer_email: orderForm.customer_email
      });
      setMessage({ type: 'success', text: 'Order placed successfully!' });
      setShowOrderModal(null);
      setOrderForm({ quantity: 1, customer_email: '' });
      fetchData();
    } catch (err) {
      setMessage({ type: 'error', text: err.response?.data?.detail || 'Failed to place order' });
    }
  };

  const handleCreateProduct = async (e) => {
    e.preventDefault();
    try {
      await axios.post(`${API_BASE}/products`, productForm);
      setMessage({ type: 'success', text: 'Product added successfully!' });
      setShowProductModal(false);
      setProductForm({ name: '', price: '', stock: 0 });
      fetchData();
    } catch (err) {
      setMessage({ type: 'error', text: err.response?.data?.detail || 'Failed to add product' });
    }
  };

  if (loading) return <div className="flex items-center justify-center h-screen">Loading...</div>;

  return (
    <div className="min-h-screen">
      {/* Navbar */}
      <nav className="glass sticky top-0 z-10 px-6 py-4 flex justify-between items-center mb-8">
        <div className="flex items-center gap-2">
          <div className="bg-primary p-2 rounded-xl">
            <ShoppingBag className="text-white" size={24} />
          </div>
          <h1 className="text-2xl font-bold tracking-tight">Cloud Store</h1>
        </div>
        <div className="flex items-center gap-4">
          <button 
            onClick={() => setActiveTab('products')} 
            className={`btn ${activeTab === 'products' ? 'btn-primary' : 'btn-ghost'}`}
          >
            <Package size={20} /> Products
          </button>
          <button 
            onClick={() => setActiveTab('orders')} 
            className={`btn ${activeTab === 'orders' ? 'btn-primary' : 'btn-ghost'}`}
          >
            <Clock size={20} /> Orders
          </button>
        </div>
      </nav>

      <main className="max-w-7xl mx-auto px-6 pb-12">
        {message && (
          <div className={`mb-6 p-4 rounded-xl flex items-center gap-3 animate-slide-in ${
            message.type === 'success' ? 'bg-accent/20 text-accent border border-accent/30' : 'bg-error/20 text-error border border-error/30'
          }`}>
            {message.type === 'success' ? <CheckCircle2 size={20} /> : <AlertCircle size={20} />}
            {message.text}
            <button onClick={() => setMessage(null)} className="ml-auto opacity-70">✕</button>
          </div>
        )}

        {activeTab === 'products' ? (
          <section className="animate-fade-in">
            <div className="flex justify-between items-center mb-8">
              <div>
                <h2 className="text-3xl font-bold">Product Catalog</h2>
                <p className="text-text-muted mt-1">Manage and browse your cloud inventory</p>
              </div>
              <button onClick={() => setShowProductModal(true)} className="btn btn-primary">
                <Plus size={20} /> New Product
              </button>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {products.map(product => (
                <div key={product.id} className="card glass hover:scale-[1.02] transition-transform duration-300 flex flex-col">
                  <div className="flex justify-between items-start mb-4">
                    <h3 className="text-xl font-bold">{product.name}</h3>
                    <span className="text-2xl font-bold text-primary">${product.price}</span>
                  </div>
                  <div className="flex items-center gap-2 text-text-muted mb-6">
                    <TrendingUp size={16} />
                    <span>{product.stock} in stock</span>
                  </div>
                  <button 
                    onClick={() => setShowOrderModal(product)} 
                    className="btn btn-primary w-full mt-auto"
                    disabled={product.stock === 0}
                  >
                    {product.stock === 0 ? 'Out of Stock' : 'Order Now'}
                  </button>
                </div>
              ))}
            </div>
          </section>
        ) : (
          <section className="animate-fade-in">
             <div className="mb-8">
                <h2 className="text-3xl font-bold">Order History</h2>
                <p className="text-text-muted mt-1">Real-time status of all placements</p>
              </div>
              
              <div className="glass card overflow-hidden p-0">
                <table className="w-full text-left">
                  <thead className="bg-white/5">
                    <tr>
                      <th className="px-6 py-4 font-semibold">Order ID</th>
                      <th className="px-6 py-4 font-semibold">Customer</th>
                      <th className="px-6 py-4 font-semibold">Product</th>
                      <th className="px-6 py-4 font-semibold">Total</th>
                      <th className="px-6 py-4 font-semibold">Status</th>
                      <th className="px-6 py-4 font-semibold">Date</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-white/10">
                    {orders.map(order => (
                      <tr key={order.order_id} className="hover:bg-white/5 transition-colors">
                        <td className="px-6 py-4 font-mono text-sm">{order.order_id}</td>
                        <td className="px-6 py-4">{order.customer_email}</td>
                        <td className="px-6 py-4">
                          <div className="flex flex-col">
                            <span>{order.product_name}</span>
                            <span className="text-xs text-text-muted">Qty: {order.quantity}</span>
                          </div>
                        </td>
                        <td className="px-6 py-4 font-bold">${order.total_price.toFixed(2)}</td>
                        <td className="px-6 py-4">
                          <span className="badge badge-success">Confirmed</span>
                        </td>
                        <td className="px-6 py-4 text-text-muted text-sm">
                          {new Date(order.created_at).toLocaleString()}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                {orders.length === 0 && (
                   <div className="p-12 text-center text-text-muted">
                      No orders found yet.
                   </div>
                )}
              </div>
          </section>
        )}
      </main>

      {/* Order Modal */}
      {showOrderModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-6 bg-black/60 backdrop-blur-sm">
          <div className="glass card w-full max-w-md animate-scale-in">
            <h2 className="text-2xl font-bold mb-6">Create Order</h2>
            <form onSubmit={handleCreateOrder} className="flex flex-col gap-4">
              <div>
                <label className="text-sm font-medium mb-1 block">Product</label>
                <input value={showOrderModal.name} disabled className="opacity-50" />
              </div>
              <div>
                <label className="text-sm font-medium mb-1 block">Your Email</label>
                <input 
                  type="email" 
                  required 
                  placeholder="name@example.com"
                  value={orderForm.customer_email}
                  onChange={e => setOrderForm({...orderForm, customer_email: e.target.value})}
                />
              </div>
              <div>
                <label className="text-sm font-medium mb-1 block">Quantity (Max: {showOrderModal.stock})</label>
                <input 
                  type="number" 
                  min="1" 
                  max={showOrderModal.stock}
                  required
                  value={orderForm.quantity}
                  onChange={e => setOrderForm({...orderForm, quantity: e.target.value})}
                />
              </div>
              <div className="flex gap-4 mt-4">
                <button type="button" onClick={() => setShowOrderModal(null)} className="btn btn-ghost flex-1">Cancel</button>
                <button type="submit" className="btn btn-primary flex-1">Confirm Order</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Product Modal */}
      {showProductModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-6 bg-black/60 backdrop-blur-sm">
          <div className="glass card w-full max-w-md animate-scale-in">
            <h2 className="text-2xl font-bold mb-6">Add New Product</h2>
            <form onSubmit={handleCreateProduct} className="flex flex-col gap-4">
              <div>
                <label className="text-sm font-medium mb-1 block">Product Name</label>
                <input 
                  required 
                  placeholder="e.g. Wireless Headset"
                  value={productForm.name}
                  onChange={e => setProductForm({...productForm, name: e.target.value})}
                />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="text-sm font-medium mb-1 block">Price ($)</label>
                  <input 
                    type="number" 
                    step="0.01"
                    required 
                    value={productForm.price}
                    onChange={e => setProductForm({...productForm, price: e.target.value})}
                  />
                </div>
                <div>
                  <label className="text-sm font-medium mb-1 block">Initial Stock</label>
                  <input 
                    type="number" 
                    required 
                    value={productForm.stock}
                    onChange={e => setProductForm({...productForm, stock: e.target.value})}
                  />
                </div>
              </div>
              <div className="flex gap-4 mt-4">
                <button type="button" onClick={() => setShowProductModal(null)} className="btn btn-ghost flex-1">Cancel</button>
                <button type="submit" className="btn btn-primary flex-1">Add Product</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* CSS Animations */}
      <style>{`
        @keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
        @keyframes slideIn { from { transform: translateX(-20px); opacity: 0; } to { transform: translateX(0); opacity: 1; } }
        @keyframes scaleIn { from { transform: scale(0.95); opacity: 0; } to { transform: scale(1); opacity: 1; } }
        .animate-fade-in { animation: fadeIn 0.5s ease forwards; }
        .animate-slide-in { animation: slideIn 0.3s ease forwards; }
        .animate-scale-in { animation: scaleIn 0.2s ease forwards; }
      `}</style>
    </div>
  );
}

export default App;
