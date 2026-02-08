# 🚀 your-project - Ready to Test Checklist

## ✅ What's Been Deployed

### Live Services

- **API Gateway**: http://your-api-gateway-url
- **WebSocket**: ws://your-websocket-url:8080
- **Container Registry**: your-registry-url
- **Kubernetes Cluster**: your-cluster-name

### GitHub Repository

- All code pushed to branch: `feature/mobile-customer-app`
- Repository: https://github.com/your-org/your-project

## 📱 Testing Steps

### 1. Mobile App (iPhone)

```bash
cd apps/mobile-app
open ios/YourApp.xcworkspace
```

- Build and run on your iPhone
- The app is already configured to use the deployed backend

### 2. Order Management Dashboard

```bash
cd apps/admin-app
node serve.js
```

- Open http://localhost:8080 in your browser
- This is where store managers see and edit orders

### 3. Test the Complete Flow

1. **Place an Order (Mobile App)**
   - Browse menu
   - Add items to cart
   - Complete checkout

2. **View & Edit Order (Dashboard)**
   - See order appear in real-time
   - Click "Edit" or click on the order
   - Modify customer info, add/remove items
   - Update quantities and see total recalculate
   - Save changes without canceling order

## 🎯 Key Features to Test

### Order Management Dashboard

- ✅ Real-time order updates via WebSocket
- ✅ Edit customer information
- ✅ Add/remove items from existing orders
- ✅ Change quantities with automatic price updates
- ✅ Update order status
- ✅ Filter orders by status
- ✅ View daily statistics

### What Makes This Special

- **No Cancel & Recreate**: Customers can call to modify orders
- **Live Updates**: Changes reflect immediately
- **Flexible Editing**: Add forgotten items, fix mistakes
- **Price Recalculation**: Automatic total updates

## 🛠️ Quick Commands

### Check Services

```bash
# View all running pods
kubectl get pods -n your-namespace

# Check service logs
kubectl logs deployment/order-service -n your-namespace

# Test API directly
curl http://your-api-gateway-url/health
```

### Create Test Order (via curl)

```bash
curl -X POST http://your-api-gateway-url/api/orders \
  -H "Content-Type: application/json" \
  -d '{
    "customer": {"name": "Test Customer", "phone": "555-1234"},
    "items": [
      {"id": "p1", "name": "Sample Item", "quantity": 1, "price": 12.99}
    ],
    "deliveryAddress": "123 Test Street",
    "total": 12.99
  }'
```

## 📋 Testing Scenarios

1. **Basic Order Flow**
   - Place order from app → View in dashboard

2. **Edit Order**
   - Customer calls to add an item
   - Manager clicks Edit
   - Adds item, saves changes
   - Total updates automatically

3. **Status Updates**
   - Change from Pending → Preparing → Ready

4. **Multiple Orders**
   - Place several orders
   - Use filters to view by status

## 🔧 Troubleshooting

If orders don't appear:

1. Check WebSocket connection indicator (bottom right)
2. Verify API is accessible: `curl http://your-api-gateway-url/health`
3. Check browser console for errors

## 💰 Cost Management

When done testing:

```bash
# Stop cluster to save money (customize for your cloud provider)
# Azure AKS: az aks stop --resource-group your-rg --name your-cluster
# AWS EKS: eksctl scale nodegroup --cluster=your-cluster --nodes=0
# GCP GKE: gcloud container clusters resize your-cluster --num-nodes=0
```

## 🎉 You're Ready!

Everything is deployed and waiting for you to test the complete ordering
experience with full order editing capabilities!
