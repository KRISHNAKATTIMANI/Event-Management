/**
 * Event Management System - Main JavaScript
 * Handles UI interactions, animations, and Firebase integration
 */

// Firebase configuration (loaded from template)
let firebaseConfig = {};
let auth = null;

// Initialize Firebase when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
    setupEventListeners();
    initializeAnimations();
});

/**
 * Initialize the application
 */
function initializeApp() {
    console.log('Initializing EventHub Application...');
    
    // Setup smooth scrolling
    setupSmoothScrolling();
    
    // Initialize tooltips and popovers
    initializeBootstrapComponents();
    
    // Setup form validations
    setupFormValidations();
    
    // Setup search functionality
    setupSearchFunctionality();
    
    console.log('Application initialized successfully');
}

/**
 * Setup event listeners for interactive elements
 */
function setupEventListeners() {
    // Mobile menu toggle
    const navbarToggler = document.querySelector('.navbar-toggler');
    if (navbarToggler) {
        navbarToggler.addEventListener('click', function() {
            this.classList.toggle('active');
        });
    }
    
    // Search form submission
    const searchForms = document.querySelectorAll('.search-form');
    searchForms.forEach(form => {
        form.addEventListener('submit', handleSearchSubmit);
    });
    
    // Event booking forms
    const bookingForms = document.querySelectorAll('.booking-form');
    bookingForms.forEach(form => {
        form.addEventListener('submit', handleBookingSubmit);
    });
    
    // File upload previews
    const fileInputs = document.querySelectorAll('input[type="file"]');
    fileInputs.forEach(input => {
        input.addEventListener('change', handleFilePreview);
    });
    
    // Dynamic content loading
    setupDynamicLoading();
}

/**
 * Initialize animations and visual effects
 */
function initializeAnimations() {
    // Check if GSAP is available
    if (typeof gsap === 'undefined') {
        return;
    }
    
    // GSAP Timeline for page load
    const tl = gsap.timeline();
    
    // Animate navigation - check if element exists
    if (document.querySelector('.navbar')) {
        tl.from('.navbar', {
            duration: 1,
            y: -100,
            opacity: 0,
            ease: 'power2.out'
        });
    }
    
    // Animate hero content - check if elements exist
    if (document.querySelector('.hero-section h1')) {
        tl.from('.hero-section h1', {
            duration: 1,
            y: 50,
            opacity: 0,
            ease: 'power2.out'
        }, '-=0.5');
    }
    
    if (document.querySelector('.hero-section p')) {
        tl.from('.hero-section p', {
            duration: 1,
            y: 30,
            opacity: 0,
            ease: 'power2.out'
        }, '-=0.7');
    }
    
    if (document.querySelector('.hero-section .btn')) {
        tl.from('.hero-section .btn', {
            duration: 0.8,
            scale: 0,
            opacity: 0,
            ease: 'back.out(1.7)'
        }, '-=0.5');
    }
    
    // Setup scroll-triggered animations
    setupScrollAnimations();
}

/**
 * Setup scroll-triggered animations
 */
function setupScrollAnimations() {
    // Check if GSAP is available
    if (typeof gsap === 'undefined') {
        return;
    }
    
    // Register ScrollTrigger plugin if available
    if (typeof ScrollTrigger !== 'undefined') {
        gsap.registerPlugin(ScrollTrigger);
        
        // Animate cards on scroll
        const cards = gsap.utils.toArray('.card');
        if (cards.length > 0) {
            cards.forEach(card => {
                gsap.from(card, {
                    scrollTrigger: {
                        trigger: card,
                        start: 'top 80%',
                        toggleActions: 'play none none reverse'
                    },
                    duration: 0.8,
                    y: 50,
                    opacity: 0,
                    ease: 'power2.out'
                });
            });
        }
        
        // Animate statistics counters
        const counters = gsap.utils.toArray('.counter');
        if (counters.length > 0) {
            counters.forEach(counter => {
                const target = parseInt(counter.getAttribute('data-count'));
                gsap.from(counter, {
                    scrollTrigger: {
                        trigger: counter,
                        start: 'top 80%',
                        toggleActions: 'play none none none'
                    },
                    duration: 2,
                    textContent: 0,
                    ease: 'power2.out',
                    snap: { textContent: 1 },
                    stagger: 0.2
                });
            });
        }
    }
    
    // Parallax effect for hero section
    window.addEventListener('scroll', () => {
        const scrolled = window.pageYOffset;
        const parallax = document.querySelector('.hero-section');
        if (parallax) {
            const speed = scrolled * 0.5;
            parallax.style.transform = `translateY(${speed}px)`;
        }
    });
}

/**
 * Setup smooth scrolling for anchor links
 */
function setupSmoothScrolling() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
}

/**
 * Initialize Bootstrap components
 */
function initializeBootstrapComponents() {
    // Initialize tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Initialize popovers
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
    
    // Initialize modals with custom animations
    document.querySelectorAll('.modal').forEach(modal => {
        modal.addEventListener('show.bs.modal', function() {
            gsap.from(this.querySelector('.modal-dialog'), {
                duration: 0.3,
                scale: 0.7,
                opacity: 0,
                ease: 'back.out(1.7)'
            });
        });
    });
}

/**
 * Setup form validations
 */
function setupFormValidations() {
    const forms = document.querySelectorAll('.needs-validation');
    
    Array.prototype.slice.call(forms).forEach(function(form) {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
                
                // Animate invalid fields
                const invalidFields = form.querySelectorAll(':invalid');
                invalidFields.forEach(field => {
                    gsap.from(field, {
                        duration: 0.3,
                        x: [-10, 10, -5, 5, 0],
                        ease: 'power2.out'
                    });
                });
            }
            
            form.classList.add('was-validated');
        }, false);
    });
    
    // Real-time validation feedback
    document.querySelectorAll('input, textarea, select').forEach(field => {
        field.addEventListener('blur', function() {
            validateField(this);
        });
        
        field.addEventListener('input', function() {
            if (this.classList.contains('is-invalid')) {
                validateField(this);
            }
        });
    });
}

/**
 * Validate individual form field
 */
function validateField(field) {
    const isValid = field.checkValidity();
    
    field.classList.remove('is-valid', 'is-invalid');
    field.classList.add(isValid ? 'is-valid' : 'is-invalid');
    
    // Custom validation messages
    const feedback = field.parentNode.querySelector('.invalid-feedback');
    if (feedback && !isValid) {
        if (field.type === 'email' && field.value) {
            feedback.textContent = 'Please enter a valid email address.';
        } else if (field.hasAttribute('minlength') && field.value.length < field.minLength) {
            feedback.textContent = `Please enter at least ${field.minLength} characters.`;
        }
    }
}

/**
 * Setup search functionality
 */
function setupSearchFunctionality() {
    const searchInputs = document.querySelectorAll('.search-input');
    
    searchInputs.forEach(input => {
        let searchTimeout;
        
        input.addEventListener('input', function() {
            clearTimeout(searchTimeout);
            const query = this.value.trim();
            
            if (query.length >= 3) {
                searchTimeout = setTimeout(() => {
                    performSearch(query);
                }, 500);
            } else if (query.length === 0) {
                clearSearchResults();
            }
        });
    });
}

/**
 * Perform search operation
 */
function performSearch(query) {
    const searchResults = document.querySelector('.search-results');
    
    if (searchResults) {
        searchResults.innerHTML = '<div class="text-center"><div class="spinner-border text-primary" role="status"></div></div>';
        
        // Simulate API call (replace with actual endpoint)
        setTimeout(() => {
            displaySearchResults(query);
        }, 1000);
    }
}

/**
 * Display search results
 */
function displaySearchResults(query) {
    const searchResults = document.querySelector('.search-results');
    
    if (searchResults) {
        // Animate results appearance
        gsap.from(searchResults.children, {
            duration: 0.5,
            y: 20,
            opacity: 0,
            stagger: 0.1,
            ease: 'power2.out'
        });
    }
}

/**
 * Clear search results
 */
function clearSearchResults() {
    const searchResults = document.querySelector('.search-results');
    if (searchResults) {
        searchResults.innerHTML = '';
    }
}

/**
 * Handle search form submission
 */
function handleSearchSubmit(e) {
    const form = e.target;
    const query = form.querySelector('.search-input').value.trim();
    
    if (!query) {
        e.preventDefault();
        showNotification('Please enter a search term', 'warning');
        return;
    }
    
    showLoadingState(form);
}

/**
 * Handle booking form submission
 */
function handleBookingSubmit(e) {
    const form = e.target;
    const submitBtn = form.querySelector('button[type="submit"]');
    
    showLoadingState(submitBtn);
    
    // Add animation to form
    gsap.to(form, {
        duration: 0.3,
        scale: 0.98,
        ease: 'power2.out'
    });
    
    setTimeout(() => {
        gsap.to(form, {
            duration: 0.3,
            scale: 1,
            ease: 'power2.out'
        });
    }, 300);
}

/**
 * Handle file upload preview
 */
function handleFilePreview(e) {
    const file = e.target.files[0];
    const preview = document.querySelector('.file-preview');
    
    if (file && preview) {
        const reader = new FileReader();
        
        reader.onload = function(e) {
            preview.innerHTML = `<img src="${e.target.result}" class="img-fluid rounded" style="max-height: 200px;" alt="Preview">`;
            
            // Animate preview appearance
            gsap.from(preview.querySelector('img'), {
                duration: 0.5,
                scale: 0,
                opacity: 0,
                ease: 'back.out(1.7)'
            });
        };
        
        reader.readAsDataURL(file);
    }
}

/**
 * Setup dynamic content loading
 */
function setupDynamicLoading() {
    const loadMoreBtns = document.querySelectorAll('.load-more');
    
    loadMoreBtns.forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            
            const container = document.querySelector(this.getAttribute('data-target'));
            if (container) {
                showLoadingState(this);
                
                // Simulate loading delay
                setTimeout(() => {
                    loadMoreContent(container, this);
                }, 1000);
            }
        });
    });
}

/**
 * Load more content dynamically
 */
function loadMoreContent(container, button) {
    // Simulate new content
    const newContent = document.createElement('div');
    newContent.className = 'col-md-6 col-lg-4 mb-4';
    newContent.innerHTML = `
        <div class="card h-100 hover-lift">
            <div class="card-body">
                <h5 class="card-title">New Event</h5>
                <p class="card-text">This is a dynamically loaded event.</p>
            </div>
        </div>
    `;
    
    container.appendChild(newContent);
    
    // Animate new content
    gsap.from(newContent, {
        duration: 0.8,
        y: 50,
        opacity: 0,
        ease: 'power2.out'
    });
    
    hideLoadingState(button);
}

/**
 * Show loading state for buttons and forms
 */
function showLoadingState(element) {
    if (element.tagName === 'BUTTON') {
        const originalText = element.innerHTML;
        element.setAttribute('data-original-text', originalText);
        element.innerHTML = '<span class="spinner-border spinner-border-sm me-2" role="status"></span>Loading...';
        element.disabled = true;
    } else if (element.tagName === 'FORM') {
        const submitBtn = element.querySelector('button[type="submit"]');
        if (submitBtn) {
            showLoadingState(submitBtn);
        }
    }
}

/**
 * Hide loading state
 */
function hideLoadingState(element) {
    if (element.tagName === 'BUTTON') {
        const originalText = element.getAttribute('data-original-text');
        if (originalText) {
            element.innerHTML = originalText;
            element.removeAttribute('data-original-text');
        }
        element.disabled = false;
    }
}

/**
 * Show notification messages
 */
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    notification.style.cssText = 'top: 100px; right: 20px; z-index: 9999; min-width: 300px;';
    notification.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(notification);
    
    // Animate notification
    gsap.from(notification, {
        duration: 0.5,
        x: 300,
        opacity: 0,
        ease: 'power2.out'
    });
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        if (notification.parentNode) {
            gsap.to(notification, {
                duration: 0.5,
                x: 300,
                opacity: 0,
                ease: 'power2.in',
                onComplete: () => {
                    if (notification.parentNode) {
                        notification.remove();
                    }
                }
            });
        }
    }, 5000);
}

/**
 * Utility function to format currency
 */
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR'
    }).format(amount);
}

/**
 * Utility function to format date
 */
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-IN', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });
}

/**
 * Utility function to debounce function calls
 */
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

/**
 * Check if user is on mobile device
 */
function isMobileDevice() {
    return window.innerWidth <= 768;
}

/**
 * Lazy load images
 */
function setupLazyLoading() {
    const images = document.querySelectorAll('img[data-src]');
    
    const imageObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const img = entry.target;
                img.src = img.dataset.src;
                img.classList.remove('lazy');
                observer.unobserve(img);
            }
        });
    });
    
    images.forEach(img => imageObserver.observe(img));
}

/**
 * Handle window resize events
 */
window.addEventListener('resize', debounce(() => {
    // Recalculate layouts if needed
    if (typeof AOS !== 'undefined') {
        AOS.refresh();
    }
}, 250));

/**
 * Handle page visibility change
 */
document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'visible') {
        // Page became visible - refresh animations if needed
        if (typeof AOS !== 'undefined') {
            AOS.refresh();
        }
    }
});

// Export utilities for use in other scripts
window.EventHub = {
    showNotification,
    formatCurrency,
    formatDate,
    showLoadingState,
    hideLoadingState,
    isMobileDevice
};