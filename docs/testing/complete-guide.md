# Complete Ordering Test Guide

This guide walks you through testing the entire order flow from mobile app to order management.

## Overview

You'll be testing:

1. **Mobile App** - Place orders from your iPhone
2. **Order Management Dashboard** - View and manage orders as a store manager
3. **Kitchen Display System (KDS)** - See orders flow to kitchen staff

## Part 1: Mobile App Setup (iPhone)

### Step 1: Configure the App

```bash
cd apps/mobile-app

# The .env file has been created with:
# API_URL=http://your-api-gateway-url
# WS_URL=ws://your-websocket-url:8080
```

### Step 2: Open in Xcode

```bash
open ios/YourApp.xcworkspace
```

### Step 3: Configure Xcode

1. Select your iPhone from the device dropdown (not simulator)
2. Sign the app with your Apple Developer account:
   - Click on "YourApp" in the project navigator
   - Go to "Signing & Capabilities" tab
   - Select your team
   - Bundle identifier should be unique (e.g., `com.yourname.your-org`)

### Step 4: Build and Run

1. Connect your iPhone via USB
2. Trust the computer on your iPhone if prompted
3. Press `Cmd+R` or click the Run button
4. If prompted on first run, go to Settings > General > Device Management on your iPhone and trust your developer certificate

## Part 2: Order Management Dashboard

### Step 1: Start the Dashboard

In a new terminal:

```bash
cd apps/admin-app
node serve.js
```

### Step 2: Open in Browser

Open http://localhost:8080 in your browser

You'll see:

- Real-time order list
- Order statistics
- Status filters (All, Pending, Preparing, Ready, Delivered)
- WebSocket connection status

## Part 3: Testing the Flow

### 1. Place an Order (Mobile App)

On your iPhone:

1. Open the your-project app
2. Browse the menu
3. Add items to cart:
   - Tap on an item
   - Select size and toppings
   - Add to cart
4. Go to checkout
5. Enter delivery details
6. Place order

### 2. View Order (Management Dashboard)

In your browser:

1. The new order should appear immediately at the top
2. Status will show as "pending"
3. You'll see:
   - Order number
   - Customer name and phone
   - Items ordered
   - Total price
   - Time since order

### 3. Update Order Status

You can simulate the kitchen workflow:

```javascript
// In browser console:
updateOrderStatus("ORDER-1001", "preparing"); // Kitchen starts
updateOrderStatus("ORDER-1001", "ready"); // Order ready
updateOrderStatus("ORDER-1001", "delivered"); // Order delivered
```

## Part 4: Kitchen Display System (Optional)

If you want to see the full kitchen experience:

### Start the KDS

```bash
cd apps/dashboard-app
npm start
```

Open http://localhost:3000 and select a station (e.g., Main, Sides, etc.)

Orders will appear on the appropriate station displays based on items ordered.

## Testing Scenarios

### Basic Order Flow

1. Place order from mobile app
2. See it appear in Order Management
3. Watch status updates

### Multiple Orders

1. Place several orders quickly
2. See them stack up in the dashboard
3. Filter by status

### Real-time Updates

1. Have Order Management open
2. Place order from mobile
3. Order appears without refreshing

### Edge Cases

- Order with special instructions
- Large orders with many items
- Orders during "rush" times

## Troubleshooting

### Mobile App Issues

**Can't connect to API:**

- Check your iPhone is on the same network
- Verify the API URL in .env
- Check if http is allowed in Info.plist

**Build fails:**

- Clean build folder (Cmd+Shift+K)
- Delete derived data
- Pod install in ios directory

### Order Management Issues

**Orders not appearing:**

- Check WebSocket connection status
- Verify API is running: `curl http://your-api-gateway-url/health`
- Check browser console for errors

**Can't update status:**

- Make sure you're using the exact order ID
- Check browser console for errors

### Connection Issues

**Check services:**

```bash
# Check if services are running
kubectl get pods -n your-namespace

# Check service endpoints
kubectl get svc -n your-namespace

# View logs if needed
kubectl logs deployment/order-service -n your-namespace
```

## Demo Script

For a smooth demo:

1. **Prepare**: Have Order Management dashboard open in browser
2. **Introduce**: "I'm going to place an order from the mobile app"
3. **Order**: Place a simple order (e.g., 1 item with default options)
4. **Show**: Point out the order appearing in real-time
5. **Update**: Show how kitchen staff would update status
6. **Complete**: Mark as delivered

## Notes

- Orders persist until the mock service is restarted
- The WebSocket connection provides real-time updates
- You can have multiple Order Management dashboards open
- Each order gets a unique ID (ORDER-XXXX)

## What's Next?

This demonstrates:

- ✅ Mobile ordering
- ✅ Real-time order management
- ✅ Cloud deployment
- ✅ Multi-service architecture

Future enhancements could include:

- Push notifications for order updates
- Driver assignment and tracking
- Customer order history
- Analytics and reporting
- Payment processing

---

Happy testing!
