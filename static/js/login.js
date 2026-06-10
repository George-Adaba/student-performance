document.addEventListener('DOMContentLoaded', function() {
    const emailInput = document.getElementById('email');
    const passwordInput = document.getElementById('password');
    const passwordSection = document.getElementById('passwordSection');
    const continueBtn = document.getElementById('continueBtn');
    const signInBtn = document.getElementById('signInBtn');
    const emailError = document.getElementById('emailError');
    const passwordError = document.getElementById('passwordError');
    const roleBadgeContainer = document.getElementById('roleBadgeContainer');
    const roleBadge = document.getElementById('roleBadge');
    const loginForm = document.getElementById('loginForm');

    if (passwordSection.style.display !== 'none' && roleBadge.textContent.trim()) {
        const label = roleBadge.textContent.includes('Lecturer') ? 'Lecturer' : 'Student';
        showPasswordStep(label);
    } else {
        emailInput.readOnly = false;
    }

    /**
     * Handle Continue button click - detect role
     */
    continueBtn.addEventListener('click', async function(e) {
        e.preventDefault();
        
        const email = emailInput.value.trim();
        
        if (!email) {
            emailError.textContent = 'Email is required';
            return;
        }
        
        if (!isValidEmail(email)) {
            emailError.textContent = 'Please enter a valid email address';
            return;
        }
        
        emailError.textContent = '';
        
        try {
            const response = await fetch(`/auth/detect-role?email=${encodeURIComponent(email)}`);
            const data = await response.json();
            
            if (data.role === 'student') {
                showPasswordStep('Student');
            } else if (data.role === 'lecturer') {
                showPasswordStep('Lecturer');
            } else {
                emailError.textContent = data.error || 'No account found with this email';
                passwordSection.style.display = 'none';
                roleBadgeContainer.style.display = 'none';
                continueBtn.style.display = 'block';
                signInBtn.style.display = 'none';
                emailInput.readOnly = false;
            }
        } catch (error) {
            emailError.textContent = 'Network error: ' + error.message;
        }
    });

    /**
     * Show password input and reveal sign-in button
     */
    function showPasswordStep(roleLabel) {
        // Show role badge
        roleBadgeContainer.style.display = 'block';
        roleBadge.textContent = `Signing in as ${roleLabel}`;
        if (roleLabel === 'Student') {
            roleBadge.style.backgroundColor = '#E6F1FB';
            roleBadge.style.color = '#185FA5';
        } else {
            roleBadge.style.backgroundColor = '#e3f2fd';
            roleBadge.style.color = '#1976d2';
        }
        
        // Show password section
        passwordSection.style.display = 'block';
        emailInput.readOnly = true;
        passwordInput.focus();
        
        // Switch button
        continueBtn.style.display = 'none';
        signInBtn.style.display = 'block';
    }

    /**
     * Handle form submission
     */
    loginForm.addEventListener('submit', function(e) {
        if (passwordSection.style.display === 'none'){
        e.preventDefault();
        continueBtn.click();
        return;
    }

    if (!passwordInput.value.trim()) {
        e.preventDefault();
        passwordError.textContent = 'Password is required';
    }
    });

    /**
     * Allow pressing Enter in password field
     */
    passwordInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            loginForm.submit();
        }
    });

    /**
     * Allow pressing Enter in email field to trigger continue
     */
    emailInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            continueBtn.click();
        }
    });

    /**
     * Validate email format
     */
    function isValidEmail(email) {
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return emailRegex.test(email);
    }

    /**
     * Clear error messages when user starts typing
     */
    emailInput.addEventListener('input', function() {
        emailError.textContent = '';
    });

    passwordInput.addEventListener('input', function() {
        passwordError.textContent = '';
    });
});
