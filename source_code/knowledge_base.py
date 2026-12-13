"""
knowledge_base.py
-----------------
Simulated company documents used for RAG retrieval.
"""

COMPANY_DOCUMENTS = {
    "company_policy": """
COMPANY POLICY DOCUMENT - ABC Technologies

1. REFUND POLICY
   - Refund requests must be submitted within 30 days of billing date.
   - All refunds require supervisor approval before processing.
   - Refunds are processed within 5-7 business days after approval.
   - Annual subscription refunds are prorated based on unused months.
   - Refunds are credited back to the original payment method.

2. SUBSCRIPTION CANCELLATION POLICY
   - Customers may cancel subscriptions at any time.
   - Cancellation requests require human supervisor review.
   - Service continues until end of current billing period after cancellation.
   - No partial refunds for mid-cycle cancellations unless exceptional circumstances apply.

3. ACCOUNT CLOSURE POLICY
   - Account closure requests must be submitted in writing.
   - All account closures require supervisor approval.
   - Data is retained for 90 days after closure per regulatory requirements.
   - Account reactivation is possible within 90 days of closure.

4. COMPENSATION POLICY
   - Compensation is offered for service outages exceeding 4 hours.
   - All compensation approvals must go through a human supervisor.
   - Compensation may be in the form of service credits or extended subscription.

5. ESCALATION POLICY
   - Critical issues are escalated to management upon customer request.
   - All escalations require human supervisor review and routing.
   - Response time for escalated issues: within 2 business hours.

6. SUPPORT HOURS
   - Standard support: Monday–Friday, 9 AM – 6 PM (IST)
   - Emergency support: 24/7 for critical outages
   - Response SLA: 4 hours for standard, 1 hour for critical.
""",

    "pricing_guide": """
PRICING GUIDE - ABC Technologies

SUBSCRIPTION PLANS:

1. STARTER PLAN - ₹999/month (or ₹9,999/year – save 17%)
   - Up to 5 users
   - 10 GB cloud storage
   - Basic reporting & analytics
   - Email support (48-hour response)
   - Core business management modules

2. PROFESSIONAL PLAN - ₹2,499/month (or ₹24,999/year – save 17%)
   - Up to 25 users
   - 100 GB cloud storage
   - Advanced reporting & analytics
   - Priority email + chat support (12-hour response)
   - All core modules + CRM integration
   - API access (500 calls/day)
   - Custom workflows

3. ENTERPRISE PLAN - ₹7,499/month (or ₹74,999/year – save 17%)
   - Unlimited users
   - 1 TB cloud storage
   - Full analytics suite + custom dashboards
   - 24/7 dedicated support (1-hour response SLA)
   - All modules + third-party integrations
   - Unlimited API access
   - Dedicated account manager
   - On-premise deployment option
   - Custom SLA agreements

ADD-ON SERVICES:
   - Additional storage: ₹199/10 GB/month
   - Extra API calls: ₹499/1000 calls/month
   - Premium onboarding: ₹4,999 (one-time)
   - Custom training sessions: ₹2,999/session

FREE TRIAL:
   - 14-day free trial available for Starter and Professional plans.
   - No credit card required for trial.
   - Trial includes all features of the selected plan.

PAYMENT METHODS:
   - Credit/Debit cards (Visa, MasterCard, RuPay)
   - Net banking
   - UPI payments
   - Bank transfer (Enterprise only)
""",

    "technical_manual": """
TECHNICAL MANUAL - ABC Technologies

1. SYSTEM REQUIREMENTS
   - Operating System: Windows 10+, macOS 10.14+, Ubuntu 18.04+
   - Browser: Chrome 90+, Firefox 88+, Safari 14+, Edge 90+
   - RAM: Minimum 4 GB (8 GB recommended)
   - Internet: Minimum 5 Mbps broadband connection

2. INSTALLATION GUIDE
   - Visit https://app.abctechnologies.com to access the web application.
   - For desktop app: Download installer from the customer portal.
   - Run installer as administrator on Windows.
   - Grant necessary permissions on macOS/Linux.
   - Installation takes approximately 5–10 minutes.

3. LOGIN ISSUES
   - Ensure Caps Lock is off when entering password.
   - Use "Forgot Password" link on login page for password reset.
   - Clear browser cache and cookies if login page fails to load.
   - Check if your account is active in the confirmation email.
   - Contact support if account is locked after 5 failed attempts.

4. FILE UPLOAD ISSUES
   - Supported file formats: PDF, DOCX, XLSX, PNG, JPG, CSV (max 50 MB).
   - If upload fails, check file size does not exceed 50 MB.
   - Ensure stable internet connection during upload.
   - Try clearing browser cache or using incognito mode.
   - Disable browser extensions that may interfere with uploads.
   - If application crashes on upload: update browser to latest version, or try a different browser.
   - For persistent crashes, collect browser console logs (F12 → Console) and share with support.

5. CONFIGURATION ISSUES
   - Default configuration files are located in Settings > System Config.
   - Always back up configuration before making changes.
   - After configuration changes, restart the application for changes to take effect.
   - If settings are not saved: check user permissions (Admin role required for system settings).

6. ERROR CODES
   - ERR_001: Authentication failure – re-login or reset password.
   - ERR_002: Server timeout – retry after 5 minutes.
   - ERR_003: File format not supported – check allowed formats.
   - ERR_004: Storage limit exceeded – upgrade plan or delete old files.
   - ERR_005: Permission denied – contact your account administrator.
   - ERR_500: Internal server error – contact technical support immediately.

7. PERFORMANCE TROUBLESHOOTING
   - Slow loading: clear browser cache, disable unnecessary extensions.
   - Data not syncing: check internet connection, refresh the page.
   - Export failures: ensure export file size is under 100 MB.
""",

    "faq": """
FAQ DOCUMENT - ABC Technologies

Q1: How do I reset my password?
A: Click "Forgot Password" on the login page, enter your registered email, and you will receive a password reset link within 5 minutes. The link expires in 24 hours.

Q2: Can I upgrade or downgrade my plan at any time?
A: Yes. You can change your plan at any time from Settings > Subscription. Upgrades take effect immediately; downgrades take effect at the next billing cycle.

Q3: Is my data secure?
A: Yes. We use AES-256 encryption for data at rest and TLS 1.3 for data in transit. We are ISO 27001 and SOC 2 Type II certified.

Q4: What happens if I exceed my storage limit?
A: You will receive an email notification at 80% and 95% usage. If you exceed the limit, new uploads will be blocked. You can purchase additional storage or upgrade your plan.

Q5: How do I add new users to my account?
A: Go to Settings > User Management > Add User. Enter the user's email and assign a role. They will receive an invitation email.

Q6: Can I export my data?
A: Yes. Go to Settings > Data Export and select the data range and format (CSV, Excel, PDF). Large exports may take up to 30 minutes.

Q7: What is your uptime SLA?
A: We guarantee 99.9% uptime for Professional and Enterprise plans, and 99.5% for Starter. Scheduled maintenance is communicated 48 hours in advance.

Q8: How do I cancel my subscription?
A: Go to Settings > Subscription > Cancel Subscription. Note that cancellation requires supervisor review per our policy. You will continue to have access until your current billing period ends.

Q9: Do you offer a free trial?
A: Yes, we offer a 14-day free trial for Starter and Professional plans with no credit card required.

Q10: How do I contact support?
A: Email: support@abctechnologies.com | Chat: Available in-app | Phone: 1800-XXX-XXXX (toll-free, Mon–Fri 9 AM–6 PM IST)

Q11: I need an invoice for my payment. How do I get it?
A: Invoices are automatically generated and emailed after each payment. You can also download them from Settings > Billing > Invoice History.

Q12: My application is crashing. What should I do?
A: First, try refreshing the page. If the issue persists, clear your browser cache, try a different browser, or check for system requirement compatibility. If the crash happens during file upload, ensure the file is under 50 MB and in a supported format. Contact technical support with browser console logs for persistent issues.
"""
}
