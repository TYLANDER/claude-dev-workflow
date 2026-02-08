# Testing Guide - your-project Order Flow

This guide will help you test the complete order flow from the iPhone app through to the Kitchen Display System (KDS).

## Prerequisites

- Node.js 18+ installed
- npm or yarn
- Xcode (for iOS testing)
- iOS Simulator or physical iPhone

## Quick Start

### 1. Start the Mock API Server

```bash
# Navigate to mock server
cd tools/mock-server

# Install dependencies
npm install

# Start the server
npm start
```

The mock server will run on `http://localhost:3001` and provide:

- Authentication endpoints
- Menu data
- Store information
- Order creation and tracking
- Real-time updates for KDS

### 2. Set Up the Mobile App

```bash
# Navigate to mobile app
cd apps/mobile-app

# Run setup script
node scripts/setup-local-testing.js

# Install dependencies
npm install

# iOS specific setup
cd ios && pod install && cd ..

# Start Metro bundler
npm start
```

### 3. Start the Kitchen Display System

In a new terminal:

```bash
# Navigate to KDS
cd apps/dashboard-app

# Install dependencies
npm install

# Start the development server
npm start
```

The KDS will be available at `http://localhost:3000`

### 4. Launch the Mobile App

In another terminal:

```bash
# In apps/mobile-app directory
npm run ios

# Or for a specific simulator
npx react-native run-ios --simulator="iPhone 15 Pro"
```

## Testing the Order Flow

### Step 1: Login to Mobile App

1. Open the your-project app on the simulator
2. Use test credentials:
   - Email: `test@example.com`
   - Password: any password (e.g., `test123`)

### Step 2: Browse Menu & Add Items

1. Select "Order Now" or "Menu"
2. Choose your store (Downtown location is pre-configured)
3. Browse the menu:
   - Item A (e.g., Pepperoni)
   - Item B (e.g., Garden Delight)
   - House Special
4. Customize your order:
   - Select size
   - Choose crust
   - Add/remove toppings
5. Add to cart

### Step 3: Checkout

1. Go to cart
2. Review your order
3. Select delivery or pickup
4. For delivery, use the pre-configured address
5. Choose payment method (mock payments are automatic)
6. Place order

### Step 4: Monitor Order in KDS

1. Open KDS at `http://localhost:3000`
2. Select a station (e.g., MAIN)
3. You should see the new order appear immediately
4. Order will show:
   - Order number
   - Items with modifications
   - Timer counting up
   - Customer information

### Step 5: Process Order in KDS

1. Click "Start" on the order to begin preparation
2. Order status changes to "In Progress"
3. Click "Ready" when complete
4. Order moves to expeditor view

### Step 6: Track Order in Mobile App

1. Return to the mobile app
2. Go to "Orders" or "Track Order"
3. See real-time status updates
4. Order progresses through:
   - Order Placed
   - Preparing
   - Ready
   - Out for Delivery (if delivery)

## Test Scenarios

### 1. Basic Order

- Order a single item with default options
- Verify it appears in KDS
- Complete the order flow

### 2. Complex Order

- Multiple items with customizations
- Add sides and drinks
- Different crust types and sizes
- Special instructions

### 3. Rush Order Simulation

- Place multiple orders quickly
- Watch KDS handle queue management
- Test order prioritization

### 4. Station Workflow

- Test different KDS stations
- Main station for primary items
- Sides station for appetizers
- Expeditor for final check

## Mock Data Details

### Available Test Items

**Main Items:**

- Item A ($12.99 - $21.99)
- Item B ($13.99 - $22.99)
- House Special ($15.99 - $24.99)

**Sides:**

- Breadsticks ($6.99)
- Wings ($8.99) with sauce options

**Drinks:**

- Coca-Cola ($2.99 - $3.99)
- Sprite ($2.99 - $3.99)

### Test Store

- Downtown location
- Open 10 AM - 11 PM (Fri/Sat until midnight)
- 30-minute delivery estimate
- 15-minute pickup estimate

## Troubleshooting

### Mobile App Issues

1. **Can't connect to API:**
   - Ensure mock server is running
   - Check `.env` file has correct `API_BASE_URL`
   - For Android emulator, API URL should use `10.0.2.2` instead of `localhost`

2. **Build errors:**

   ```bash
   # Clean and rebuild
   cd ios && rm -rf build && pod install
   cd .. && npm run ios -- --reset-cache
   ```

3. **Metro bundler issues:**
   ```bash
   # Reset Metro cache
   npx react-native start --reset-cache
   ```

### KDS Issues

1. **Orders not appearing:**
   - Check browser console for WebSocket connection
   - Ensure mock server is running
   - Refresh the KDS page

2. **Connection errors:**
   - KDS connects via Server-Sent Events (SSE)
   - Check network tab in browser dev tools

### Mock Server Issues

1. **Port already in use:**

   ```bash
   # Kill process on port 3001
   lsof -ti:3001 | xargs kill -9
   ```

2. **Orders not updating:**
   - Check server console for errors
   - Restart the mock server

## Advanced Testing

### Performance Testing

- Place 10+ orders rapidly
- Monitor KDS performance
- Check order queue management

### Error Scenarios

- Network disconnection
- Invalid menu items
- Payment failures (configure in mock server)

### Multi-Station Testing

- Open multiple KDS instances
- Set different stations
- Test order routing between stations

## Development Tips

1. **Hot Reload:** Both mobile app and KDS support hot reload
2. **Redux DevTools:** Install browser extension to monitor state
3. **Network Inspector:** Use Flipper or React Native Debugger
4. **Console Logs:** Mock server logs all requests/responses

## Next Steps

Once you've verified the basic flow works:

1. **Real Backend Integration:**
   - Replace mock API URL with actual backend
   - Configure real payment processing
   - Set up actual user accounts

2. **Cloud Services:**
   - Configure speech services for voice ordering (e.g., Azure Speech, AWS Transcribe, Google Speech-to-Text)
   - Set up application monitoring (e.g., Application Insights, Datadog, New Relic)
   - Configure real push notifications

3. **Production Testing:**
   - Test with real store data
   - Verify payment processing
   - Test order fulfillment workflow

## Support

If you encounter issues:

1. Check the console logs in all three applications
2. Verify all services are running
3. Check network requests in browser/app dev tools
4. Review the error messages for specific guidance

Happy testing!
