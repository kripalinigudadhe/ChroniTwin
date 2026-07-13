# ChroniTwin Backend REST API Documentation

This API documentation details all available endpoints in the ChroniTwin Flask backend, including payload requirements, headers, and sample responses.

## Authentication System (`/api/auth`)

### 1. User Registration
* **Endpoint**: `POST /api/auth/register`
* **Content-Type**: `application/json`
* **Request Body**:
  ```json
  {
    "username": "JohnDoe",
    "email": "johndoe@example.com",
    "password": "strongpassword123"
  }
  ```
* **Success Response (201 Created)**:
  ```json
  {
    "success": true,
    "message": "Registration successful.",
    "access_token": "JWT_ACCESS_TOKEN_STRING...",
    "user": {
      "id": 1,
      "username": "JohnDoe",
      "email": "johndoe@example.com",
      "createdAt": "2026-06-26T04:24:24",
      "profile": {
        "bio": "",
        "avatar": "🧠",
        "emotionalScore": 75,
        "memberSince": "2026-06-26T04:24:24"
      }
    }
  }
  ```

### 2. User Login
* **Endpoint**: `POST /api/auth/login`
* **Content-Type**: `application/json`
* **Request Body**:
  ```json
  {
    "email": "johndoe@example.com",
    "password": "strongpassword123"
  }
  ```
* **Success Response (200 OK)**:
  ```json
  {
    "success": true,
    "message": "Login successful.",
    "access_token": "JWT_ACCESS_TOKEN_STRING...",
    "user": {
      "id": 1,
      "username": "JohnDoe",
      "email": "johndoe@example.com",
      "createdAt": "2026-06-26T04:24:24",
      "profile": {
        "bio": "",
        "avatar": "🧠",
        "emotionalScore": 75,
        "memberSince": "2026-06-26T04:24:24"
      }
    }
  }
  ```

### 3. Forgot Password (OTP Generation)
* **Endpoint**: `POST /api/auth/forgot-password`
* **Content-Type**: `application/json`
* **Request Body**:
  ```json
  {
    "email": "johndoe@example.com"
  }
  ```
* **Success Response (200 OK)**:
  ```json
  {
    "success": true,
    "message": "OTP sent successfully to your email (simulated). Check server console output.",
    "otp": "123456"
  }
  ```

### 4. Reset Password
* **Endpoint**: `POST /api/auth/reset-password`
* **Content-Type**: `application/json`
* **Request Body**:
  ```json
  {
    "email": "johndoe@example.com",
    "otp": "123456",
    "password": "newsecurepassword456"
  }
  ```
* **Success Response (200 OK)**:
  ```json
  {
    "success": true,
    "message": "Password reset successful."
  }
  ```

---

## Profile Management (`/api/profile`)

### 1. View Profile
* **Endpoint**: `GET /api/profile`
* **Headers**: `Authorization: Bearer <JWT_TOKEN>`
* **Success Response (200 OK)**:
  ```json
  {
    "success": true,
    "username": "JohnDoe",
    "email": "johndoe@example.com",
    "avatar": "🧠",
    "bio": "Reflecting on growth",
    "emotionalScore": 75,
    "memberSince": "2026-06-26T04:24:24"
  }
  ```

### 2. Update Profile
* **Endpoint**: `PUT /api/profile`
* **Headers**: `Authorization: Bearer <JWT_TOKEN>`
* **Content-Type**: `application/json`
* **Request Body**:
  ```json
  {
    "username": "JohnDoeUpdated",
    "email": "johndoe@example.com",
    "avatar": "🤖",
    "bio": "Upgraded digital mind state."
  }
  ```
* **Success Response (200 OK)**:
  ```json
  {
    "success": true,
    "message": "Profile updated successfully.",
    "user": {
      "id": 1,
      "username": "JohnDoeUpdated",
      "email": "johndoe@example.com",
      "createdAt": "2026-06-26T04:24:24",
      "profile": {
        "bio": "Upgraded digital mind state.",
        "avatar": "🤖",
        "emotionalScore": 75,
        "memberSince": "2026-06-26T04:24:24"
      }
    }
  }
  ```

---

## Journal API (`/api/journal`)

### 1. Retrieve Journal Entries
* **Endpoint**: `GET /api/journal`
* **Headers**: `Authorization: Bearer <JWT_TOKEN>`
* **Success Response (200 OK)**:
  ```json
  [
    {
      "id": 1,
      "date": "2026-06-26",
      "mood": "😊",
      "text": "Completed the backend implementation plan!",
      "title": "Completed the backend implementation..."
    }
  ]
  ```

### 2. Create Journal Entry
* **Endpoint**: `POST /api/journal`
* **Headers**: `Authorization: Bearer <JWT_TOKEN>`
* **Content-Type**: `application/json`
* **Request Body**:
  ```json
  {
    "date": "2026-06-26",
    "mood": "😊",
    "text": "Completed the backend implementation plan!"
  }
  ```
* **Success Response (210 Created)**:
  ```json
  {
    "success": true,
    "message": "Journal entry saved successfully.",
    "entry": {
      "id": 1,
      "date": "2026-06-26",
      "mood": "😊",
      "text": "Completed the backend implementation plan!",
      "title": "Completed the backend implementation..."
    }
  }
  ```

---

## Memories Vault API (`/api/memories`)

### 1. Get Memories
* **Endpoint**: `GET /api/memories`
* **Headers**: `Authorization: Bearer <JWT_TOKEN>`
* **Success Response (200 OK)**:
  ```json
  [
    {
      "id": 1,
      "title": "Summer Outing",
      "date": "2026-06-20",
      "type": "Image",
      "description": "Family trip to the mountains.",
      "tags": "family, nature",
      "fileBase64": "data:image/png;base64,iVBORw0KGgoAAAANS..."
    }
  ]
  ```

### 2. Save Memory
* **Endpoint**: `POST /api/memories`
* **Headers**: `Authorization: Bearer <JWT_TOKEN>`
* **Content-Type**: `application/json`
* **Request Body**:
  ```json
  {
    "title": "Summer Outing",
    "date": "2026-06-20",
    "type": "Image",
    "description": "Family trip to the mountains.",
    "tags": "family, nature",
    "fileBase64": "data:image/png;base64,iVBORw0KGgoAAAANS..."
  }
  ```
* **Success Response (201 Created)**:
  ```json
  {
    "success": true,
    "message": "Memory saved to vault successfully.",
    "memory": {
      "id": 1,
      "title": "Summer Outing",
      "date": "2026-06-20",
      "type": "Image",
      "description": "Family trip to the mountains.",
      "tags": "family, nature",
      "fileBase64": "data:image/png;base64,iVBORw0KGgoAAAANS..."
    }
  }
  ```

---

## AI Twin Chat & Analytics API (`/api/chat` & `/api/dashboard`)

### 1. Send Message to AI Twin
* **Endpoint**: `POST /api/chat`
* **Headers**: `Authorization: Bearer <JWT_TOKEN>`
* **Content-Type**: `application/json`
* **Request Body**:
  ```json
  {
    "message": "Hey twin, what is our focus point today?"
  }
  ```
* **Success Response (200 OK)**:
  ```json
  {
    "success": true,
    "response": "Hello. I see we have been writing in our journal and building our memory vault. We are focusing on our emotional resonance."
  }
  ```

### 2. Get AI Chat History
* **Endpoint**: `GET /api/chat/history`
* **Headers**: `Authorization: Bearer <JWT_TOKEN>`
* **Success Response (200 OK)**:
  ```json
  [
    {
      "id": 1,
      "sender": "user",
      "message": "Hey twin, what is our focus point today?",
      "timestamp": "2026-06-26T04:25:00"
    },
    {
      "id": 2,
      "sender": "ai",
      "message": "Hello. I see we have been writing in our journal...",
      "timestamp": "2026-06-26T04:25:01"
    }
  ]
  ```

### 3. Generate Twin Traits (Twin Profile page)
* **Endpoint**: `POST /api/chat/twin-traits`
* **Headers**: `Authorization: Bearer <JWT_TOKEN>`
* **Content-Type**: `application/json`
* **Request Body**:
  ```json
  {
    "name": "John Doe",
    "age": 28,
    "interests": "coding, writing, ethics",
    "mood": "Calm and focused"
  }
  ```
* **Success Response (200 OK)**:
  ```json
  {
    "success": true,
    "emotionPred": "Your twin reflects high focus and cognitive clarity.",
    "personalityPred": "Analytical logic combined with deep introspection.",
    "behaviorPred": "Recommended: continue structured planning and documentation."
  }
  ```

### 4. Fetch Dashboard Analytics
* **Endpoint**: `GET /api/dashboard/stats`
* **Headers**: `Authorization: Bearer <JWT_TOKEN>`
* **Success Response (200 OK)**:
  ```json
  {
    "success": true,
    "userName": "JohnDoe",
    "createdAt": "2026-06-26T04:24:24",
    "emotionalScore": 85,
    "emotionalStatus": "Optimal / High Resonance",
    "memoriesCount": 12,
    "journalsCount": 5,
    "growthIndex": "94%",
    "streakDays": 4,
    "activities": [
      {
        "type": "memory",
        "title": "Memory Added",
        "description": "Summer Outing",
        "timestamp": "2026-06-26T04:24:45"
      }
    ],
    "insights": {
      "text": "Maintain your balanced mood patterns by taking a short walk today.",
      "dominantType": "Analytical",
      "dominantPct": "65%",
      "memoryRecallRate": "92%"
    }
  }
  ```

---

## Settings API (`/api/settings`)

### 1. View Settings
* **Endpoint**: `GET /api/settings`
* **Headers**: `Authorization: Bearer <JWT_TOKEN>`
* **Success Response (200 OK)**:
  ```json
  {
    "success": true,
    "settings": {
      "aiInsights": true,
      "memoryReminders": true,
      "systemUpdates": true,
      "theme": "dark"
    }
  }
  ```

### 2. Update Settings
* **Endpoint**: `PUT /api/settings`
* **Headers**: `Authorization: Bearer <JWT_TOKEN>`
* **Content-Type**: `application/json`
* **Request Body**:
  ```json
  {
    "aiInsights": false,
    "memoryReminders": true,
    "systemUpdates": true
  }
  ```
* **Success Response (200 OK)**:
  ```json
  {
    "success": true,
    "message": "Settings updated successfully.",
    "settings": {
      "aiInsights": false,
      "memoryReminders": true,
      "systemUpdates": true,
      "theme": "dark"
    }
  }
  ```
