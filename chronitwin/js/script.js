// ============================================
// ChroniTwin - Main Script
// ============================================

// Mobile Menu Toggle
const hamburger = document.querySelector(".hamburger")
const navLinks = document.querySelector(".nav-links")

if (hamburger) {
  hamburger.addEventListener("click", () => {
    navLinks.style.display = navLinks.style.display === "flex" ? "none" : "flex"
  })
}

// LocalStorage for Mock Login System
const AUTH_KEY = "ChroniTwin_user"
const USERS_KEY = "ChroniTwin_users"

class AuthManager {
  static getToken() {
    return localStorage.getItem("chronitwin_token")
  }

  static setToken(token) {
    localStorage.setItem("chronitwin_token", token)
  }

  static getCurrentUser() {
    const user = localStorage.getItem("chronitwin_user")
    return user ? JSON.parse(user) : null
  }

  static setCurrentUser(user) {
    localStorage.setItem("chronitwin_user", JSON.stringify(user))
  }

  static logout() {
    localStorage.removeItem("chronitwin_token")
    localStorage.removeItem("chronitwin_user")
  }

  static async register(username, email, password) {
    try {
      const response = await fetch("/api/auth/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, email, password })
      })
      const data = await response.json()
      if (data.success) {
        this.setToken(data.access_token)
        this.setCurrentUser(data.user)
        return { success: true }
      }
      return { success: false, message: data.message }
    } catch (e) {
      return { success: false, message: "Connection to authentication server failed." }
    }
  }

  static async login(email, password) {
    try {
      const response = await fetch("/api/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password })
      })
      const data = await response.json()
      if (data.success) {
        this.setToken(data.access_token)
        this.setCurrentUser(data.user)
        return { success: true }
      }
      return { success: false, message: data.message }
    } catch (e) {
      return { success: false, message: "Connection to authentication server failed." }
    }
  }

  static async saveUser(user) {
    try {
      const token = this.getToken()
      const response = await fetch("/api/profile", {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${token}`
        },
        body: JSON.stringify({
          username: user.username || user.name,
          email: user.email,
          avatar: user.avatar || user.avatarEmoji || "🧠",
          bio: user.bio || ""
        })
      })
      const data = await response.json()
      if (data.success) {
        this.setCurrentUser(data.user)
        return { success: true }
      }
      return { success: false, message: data.message }
    } catch (e) {
      return { success: false, message: "Connection to profile server failed." }
    }
  }

  static async updateUser(user) {
    return this.saveUser(user)
  }
}

// Smooth Scroll
document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
  anchor.addEventListener("click", function (e) {
    e.preventDefault()
    const target = document.querySelector(this.getAttribute("href"))
    if (target) {
      target.scrollIntoView({ behavior: "smooth" })
    }
  })
})

// Active Nav Link
function setActiveNav() {
  const currentPage = window.location.pathname.split("/").pop() || "index.html"
  document.querySelectorAll(".nav-link").forEach((link) => {
    const href = link.getAttribute("href")
    if (href === currentPage || (currentPage === "" && href === "index.html")) {
      link.classList.add("active")
    } else {
      link.classList.remove("active")
    }
  })
}

setActiveNav()

// Animation Observer
const observerOptions = {
  threshold: 0.1,
  rootMargin: "0px 0px -100px 0px",
}

const observer = new IntersectionObserver((entries) => {
  entries.forEach((entry) => {
    if (entry.isIntersecting) {
      entry.target.style.opacity = "1"
      entry.target.style.transform = "translateY(0)"
    }
  })
}, observerOptions)

document.querySelectorAll(".feature-card, .section-content").forEach((el) => {
  el.style.opacity = "0"
  el.style.transform = "translateY(20px)"
  el.style.transition = "all 0.6s ease"
  observer.observe(el)
})

// Export for use in other scripts
window.AuthManager = AuthManager
