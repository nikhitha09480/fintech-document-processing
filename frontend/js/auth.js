// ================================
// Authentication JavaScript
// ================================

// DOM Elements
const loginForm = document.getElementById('loginForm');
const registerForm = document.getElementById('registerForm');
const toast = document.getElementById('toast');
const toastMessage = document.getElementById('toastMessage');
const themeToggleAuth = document.getElementById('themeToggleAuth');

// ================================
// Theme Management
// ================================
function initTheme() {
    const savedTheme = localStorage.getItem('theme') || 'light';
    document.documentElement.setAttribute('data-theme', savedTheme);
    updateThemeIcon(savedTheme);
}

function updateThemeIcon(theme) {
    if (themeToggleAuth) {
        const icon = themeToggleAuth.querySelector('i');
        icon.className = theme === 'dark' ? 'fas fa-sun' : 'fas fa-moon';
    }
}

if (themeToggleAuth) {
    themeToggleAuth.addEventListener('click', () => {
        const currentTheme = document.documentElement.getAttribute('data-theme');
        const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
        document.documentElement.setAttribute('data-theme', newTheme);
        localStorage.setItem('theme', newTheme);
        updateThemeIcon(newTheme);
        showToast(`Switched to ${newTheme} mode`);
    });
}

// ================================
// Toast Notification
// ================================
function showToast(message, duration = 3000) {
    toastMessage.textContent = message;
    toast.classList.remove('hidden');
    setTimeout(() => {
        toast.classList.add('hidden');
    }, duration);
}

// ================================
// Password Toggle
// ================================
const togglePasswordButtons = [
    { btn: 'togglePassword', input: 'password' },
    { btn: 'toggleRegPassword', input: 'regPassword' },
    { btn: 'toggleConfirmPassword', input: 'confirmPassword' }
];

togglePasswordButtons.forEach(({ btn, input }) => {
    const button = document.getElementById(btn);
    const inputField = document.getElementById(input);

    if (button && inputField) {
        button.addEventListener('click', () => {
            const type = inputField.type === 'password' ? 'text' : 'password';
            inputField.type = type;

            const icon = button.querySelector('i');
            icon.className = type === 'password' ? 'fas fa-eye' : 'fas fa-eye-slash';
        });
    }
});

// ================================
// Password Strength Checker
// ================================
const regPassword = document.getElementById('regPassword');
const strengthFill = document.getElementById('strengthFill');
const strengthText = document.getElementById('strengthText');

if (regPassword && strengthFill && strengthText) {
    regPassword.addEventListener('input', (e) => {
        const password = e.target.value;
        const strength = calculatePasswordStrength(password);

        strengthFill.className = 'strength-fill';

        if (strength < 3) {
            strengthFill.classList.add('weak');
            strengthText.textContent = 'Weak password';
            strengthText.style.color = 'var(--error)';
        } else if (strength < 5) {
            strengthFill.classList.add('medium');
            strengthText.textContent = 'Medium password';
            strengthText.style.color = 'var(--warning)';
        } else {
            strengthFill.classList.add('strong');
            strengthText.textContent = 'Strong password';
            strengthText.style.color = 'var(--success)';
        }
    });
}

function calculatePasswordStrength(password) {
    let strength = 0;

    if (password.length >= 8) strength++;
    if (password.length >= 12) strength++;
    if (/[a-z]/.test(password)) strength++;
    if (/[A-Z]/.test(password)) strength++;
    if (/[0-9]/.test(password)) strength++;
    if (/[^a-zA-Z0-9]/.test(password)) strength++;

    return strength;
}

// ================================
// Login Form Handling
// ================================
if (loginForm) {
    loginForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        const formData = new FormData(loginForm);
        const data = {
            email: formData.get('email'),
            password: formData.get('password'),
            rememberMe: formData.get('rememberMe') === 'on'
        };

        // Validate
        if (!validateEmail(data.email)) {
            showToast('Please enter a valid email address');
            return;
        }

        if (data.password.length < 6) {
            showToast('Password must be at least 6 characters');
            return;
        }

        // For demo purposes - simulate login
        showToast('Logging in...');

        setTimeout(() => {
            // Store user data
            localStorage.setItem('user', JSON.stringify({
                email: data.email,
                loggedIn: true,
                loginTime: new Date().toISOString()
            }));

            if (data.rememberMe) {
                localStorage.setItem('rememberMe', 'true');
            }

            showToast('Login successful! Redirecting...');

            setTimeout(() => {
                window.location.href = 'index.html';
            }, 1000);
        }, 1000);
    });
}

// ================================
// Registration Form Handling
// ================================
if (registerForm) {
    registerForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        const formData = new FormData(registerForm);
        const data = {
            firstName: formData.get('firstName'),
            lastName: formData.get('lastName'),
            email: formData.get('email'),
            password: formData.get('password'),
            confirmPassword: formData.get('confirmPassword'),
            organization: formData.get('organization'),
            terms: formData.get('terms') === 'on'
        };

        // Validate
        if (!data.firstName || !data.lastName) {
            showToast('Please enter your full name');
            return;
        }

        if (!validateEmail(data.email)) {
            showToast('Please enter a valid email address');
            return;
        }

        if (data.password.length < 8) {
            showToast('Password must be at least 8 characters');
            return;
        }

        if (data.password !== data.confirmPassword) {
            showToast('Passwords do not match');
            return;
        }

        if (!data.terms) {
            showToast('Please accept the terms and conditions');
            return;
        }

        // For demo purposes - simulate registration
        showToast('Creating your account...');

        setTimeout(() => {
            // Store user data
            localStorage.setItem('user', JSON.stringify({
                firstName: data.firstName,
                lastName: data.lastName,
                email: data.email,
                organization: data.organization,
                loggedIn: true,
                registeredAt: new Date().toISOString()
            }));

            showToast('Registration successful! Redirecting...');

            setTimeout(() => {
                window.location.href = 'index.html';
            }, 1000);
        }, 1000);
    });
}

// ================================
// Email Validation
// ================================
function validateEmail(email) {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
}

// ================================
// Social Login (Demo)
// ================================
const socialButtons = document.querySelectorAll('.btn-social');
socialButtons.forEach(button => {
    button.addEventListener('click', () => {
        const provider = button.querySelector('span').textContent;
        showToast(`${provider} login coming soon!`);
    });
});

// ================================
// Initialize
// ================================
document.addEventListener('DOMContentLoaded', () => {
    initTheme();

    // Check if already logged in
    const user = localStorage.getItem('user');
    if (user) {
        try {
            const userData = JSON.parse(user);
            if (userData.loggedIn) {
                // If on login/register page and already logged in, redirect
                if (window.location.pathname.includes('login.html') ||
                    window.location.pathname.includes('register.html')) {
                    showToast('Already logged in. Redirecting...');
                    setTimeout(() => {
                        window.location.href = 'index.html';
                    }, 1000);
                }
            }
        } catch (e) {
            console.error('Error parsing user data:', e);
        }
    }
});
