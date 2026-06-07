# BankReco — Frequently Asked Questions (FAQ)

> All questions a jury, professor, or developer could ask about the BankReco Final Year Project 2026.

---

## 🏗️ General Project Questions

### Q1 — What exactly is BankReco?

**A:** BankReco is a **personalized financial product recommendation** web application for BH Bank (Banque de l'Habitat, Tunisia). It analyzes each client's financial profile (income, savings, family situation, risk tolerance) and automatically recommends the most suitable banking products through an artificial intelligence engine (K-Means + cosine similarity).

---

### Q2 — What concrete problem does this project solve?

**A:** Before BankReco, bank advisors had to manually analyze each client's profile and suggest products subjectively, which was time-consuming and inconsistent. BankReco automates this analysis via ML, guarantees objectivity in recommendations, and gives clients an autonomous space to explore products suited to their profile.

---

### Q3 — What are the 3 user types and their roles?

**A:**

| Role | Access | Description |
|---|---|---|
| **Admin** | Dashboard, users, products, audit | Manages the entire system |
| **Advisor** | Client portfolio, client detail | Monitors assigned clients |
| **Client** | Recommendation dashboard, questionnaire, profile | Consults recommendations |

---

### Q4 — Why choose Django + React instead of a full-stack framework like Next.js?

**A:** Django was chosen for the backend because it has a powerful ORM, a mature authentication system, and integrates natively with Python Machine Learning libraries (scikit-learn, pandas). React was chosen for the frontend because it provides a rich SPA experience without page reloads, and a better separation of concerns between the backend API and frontend UI.

---

### Q5 — Is the project production-ready?

**A:** Partially. The foundations are solid (JWT, CORS, password hashing, separate environment variables). For actual production deployment, you would need: HTTPS (SSL), an Nginx reverse proxy, robust PostgreSQL configuration, monitoring (Sentry), and API rate limiting.

---

## ⚙️ Technical Questions — Backend

### Q6 — How does authentication work?

**A:** BankReco uses **JWT (JSON Web Token)** via the `djangorestframework-simplejwt` library. During login, the backend verifies email + password, then generates two tokens:
- **Access token** (short-lived): sent in every API request in the `Authorization: Bearer <token>` header
- **Refresh token** (long-lived): used to get a new access token without re-logging in

The tokens contain **custom claims**: `user_id`, `username`, `role`, `must_change_password`.

---

### Q7 — How are passwords stored?

**A:** Never in plain text. Django uses the **PBKDF2** algorithm (Password-Based Key Derivation Function 2) with SHA-256 and a random salt. The `set_password()` function automatically hashes the password. Verification during login uses `check_password()` which compares the hash without ever decrypting it.

---

### Q8 — What is brute-force protection and how does it work?

**A:** After **5 failed login attempts**, the account is locked for **15 minutes**. This is implemented in the `User` model with the `failed_login_attempts` and `lockout_until` fields. On every successful attempt, the counter is reset to zero. The backend returns `403 Forbidden` if the account is locked, and the frontend displays a warning modal.

---

### Q9 — How does the "Forgot Password" flow work?

**A:**
1. User clicks "Forgot password?" → modal opens
2. User enters email → `POST /api/auth/forgot-password/`
3. Backend checks if the email exists
4. If yes: generates a random temporary password (12 characters with uppercase + digit + special character)
5. Hashes this password and saves it to the DB
6. Sets `must_change_password = True` and `temp_password_expires_at = now + 24h`
7. Sends an HTML email with the temporary password
8. If the password expires before use → login refused with an error message

---

### Q10 — What is a Django REST Framework serializer?

**A:** A **serializer** is a class that converts a Python object (Django model) to JSON (to send to the frontend), and conversely converts JSON to a Python object (to validate and save to DB). It's equivalent to a Django form but for APIs. For example, `BankRecoTokenSerializer` customizes the JWT to add the role and other information.

---

### Q11 — What is a Django migration?

**A:** A migration is a Python file that describes a **database schema change** (adding a table, adding a field, changing a type...). Django generates these files automatically with `manage.py makemigrations` and applies them with `manage.py migrate`. This allows versioning the DB structure alongside the source code.

**Example:** The file `0006_user_temp_password_expires_at.py` adds the `temp_password_expires_at` field to the `User` model.

---

### Q12 — Why have two databases (SQLite and PostgreSQL)?

**A:** SQLite is used in **development** because it requires no installation — it's just a file. PostgreSQL is used in **production** because it's more robust, supports concurrency, complex transactions, and large-scale performance. The configuration is controlled by the `USE_POSTGRESQL` environment variable.

---

### Q13 — How does the role system work?

**A:** There are two levels of protection:
1. **Decorators** (HTML views): `@admin_required`, `@advisor_required`, `@client_required` in `decorators.py`
2. **DRF permission classes** (REST API): each API view checks the user's role extracted from the JWT

If a client tries to access `/api/admin/users/`, they receive `403 Forbidden`.

---

### Q14 — What is CORS and why is it necessary?

**A:** **CORS** (Cross-Origin Resource Sharing) is a browser security mechanism that blocks HTTP requests between two different origins (different domains/ports). Since the React frontend runs on port 5173 and the Django backend on port 8000, the browser would block requests without CORS configuration. The `django-cors-headers` library configures Django to allow requests from `http://localhost:5173`.

---

### Q15 — How are emails sent?

**A:** Django uses the **SMTP protocol** via the standard library `django.core.mail`. The SMTP configuration (server, port, credentials) is in environment variables. In development, you can use the `console` backend which prints the email to the terminal instead of sending it. Emails are sent in HTML (templates in `backend/templates/email/`).

---

### Q16 — Why use `python-decouple` for environment variables?

**A:** `python-decouple` reads variables from a `.env` file and allows defining **default values** and **types** (int, bool). This avoids hard-coding secrets (Django key, DB passwords, SMTP credentials) in the source code, which would be a security risk if the code is shared on GitHub.

---

### Q17 — What is Django ORM and why not write raw SQL?

**A:** Django's **ORM** (Object Relational Mapper) automatically translates Python operations into SQL queries. Instead of writing `SELECT * FROM accounts_user WHERE role='admin'`, you write `User.objects.filter(role='admin')`. Benefits: protection against SQL injection, database engine independence, and more readable and maintainable code.

---

### Q18 — What is drf-spectacular and why use it?

**A:** `drf-spectacular` automatically generates an **interactive API documentation** (Swagger UI and ReDoc) from the Django REST Framework code. It's accessible at `http://localhost:8000/api/docs/` and allows testing all endpoints directly from the browser without external tools like Postman.

---

## 🤖 Machine Learning Questions

### Q19 — How does the K-Means algorithm work?

**A:** K-Means is an **unsupervised clustering** algorithm that groups data into `k` homogeneous groups (clusters). In BankReco, `k=6` segments are defined. The algorithm:
1. Randomly initializes 6 centroids
2. Assigns each client to the nearest centroid (Euclidean distance)
3. Recalculates centroids as the average of each cluster
4. Repeats until convergence

The result: each client belongs to one segment (e.g., "young worker with modest income", "retired with assets", etc.).

---

### Q20 — What is cosine similarity and how is it used here?

**A:** **Cosine similarity** measures the angle between two vectors in a multi-dimensional space. Its value is between 0 (completely different) and 1 (perfectly aligned). In BankReco:
- The client profile is represented as a vector: `[income, savings, risk, desired_duration, ...]`
- Each banking product is also represented as a vector: `[product_risk, min_duration, rate, ...]`
- Cosine similarity between these two vectors gives the **recommendation score**
- Products with the highest scores are recommended first

---

### Q21 — Why normalize data before K-Means?

**A:** Without normalization, variables with large numerical values (e.g., income in TND) would dominate the distance calculation compared to small-scale variables (e.g., number of children between 0 and 5). Normalization (StandardScaler) brings all variables to the same scale (mean=0, std=1), making comparison fair.

---

### Q22 — How was the number of clusters k=6 decided?

**A:** The choice of k=6 is based on the **Elbow Method**: you plot the inertia (sum of distances to centroids) for different values of k. The value where the curve forms an "elbow" indicates the optimal number of clusters. For a typical banking portfolio, 6 segments corresponds to standard profiles: conservative, moderate, dynamic, retired, entrepreneur, student.

---

## ⚛️ React Frontend Questions

### Q23 — Why use TypeScript instead of JavaScript?

**A:** TypeScript adds **static typing** to JavaScript. This allows:
- Detecting errors at compile time (before execution)
- Having auto-completion in VS Code
- Implicitly documenting data types (e.g., `user: { role: 'admin' | 'advisor' | 'client' }`)
- Making code more maintainable in a multi-file project

---

### Q24 — What is Zustand and why use it instead of Redux?

**A:** **Zustand** is a very lightweight React state management library (about 1kb). Redux is more powerful but requires a lot of boilerplate code (actions, reducers, store). Zustand simplifies this with a minimal API. In BankReco, Zustand manages two stores:
- `authStore`: JWT token, user info, login state
- `themeStore`: dark/light theme

Persistence to `localStorage` is handled with Zustand's `persist()`.

---

### Q25 — How does React route protection work?

**A:** A `RequireRole` component wraps protected routes. It reads the user's role from `authStore`, and if the role doesn't match, redirects to the login page. This is a standard React Router pattern called "Protected Routes" or "Route Guards".

---

### Q26 — What is Vite and why use it instead of Create React App?

**A:** **Vite** is a modern build tool based on native browser ES Modules. Unlike Webpack (used by Create React App), Vite doesn't bundle all code at startup — it loads modules on demand. Result: nearly instant development server startup and extremely fast hot-reload (hot code replacement).

---

### Q27 — Why React Hook Form + Zod for forms?

**A:**
- **React Hook Form** manages forms performantly by avoiding unnecessary re-renders (uses refs instead of state)
- **Zod** defines a typed validation schema (TypeScript) that integrates directly with React Hook Form via `zodResolver`
- Validation errors are automatically displayed under the relevant field

**Example:** `z.string().email('Invalid email').min(1, 'Email required')` generates both validation AND the TypeScript type in a single definition.

---

### Q28 — How does FR/EN internationalization work?

**A:** `react-i18next` is configured with two translation files (`fr.json` and `en.json`). In each component, you use `const { t } = useTranslation()` then `t('translation.key')`. The active language is stored in `localStorage`. Language switching is instant (without page reload) thanks to React's reactive system.

---

### Q29 — How does dark mode work?

**A:** TailwindCSS in `class` mode watches for the presence of the `dark` class on the `<html>` element. The `themeStore` (Zustand) stores the `isDark` state and its `toggle()` method adds/removes this class. Each Tailwind color has a `dark:` variant, for example `bg-white dark:bg-gray-900`. The state persists in `localStorage`.

---

### Q30 — What is an Axios interceptor?

**A:** An **interceptor** is a function that runs automatically before every HTTP request (or after every response). In BankReco, the **request** interceptor automatically adds the `Authorization: Bearer <token>` header to all API requests, without having to do it manually for each call. There is also a **response** interceptor that handles automatic token refresh if a request returns `401 Unauthorized`.

---

### Q31 — How does React Router handle navigation between pages?

**A:** React Router is a **client-side router**: it modifies the URL in the browser without page reloads. All routes are defined in `main.tsx`. When the URL changes, React Router mounts/unmounts the corresponding components. Programmatic redirects use the `useNavigate()` hook (e.g., `navigate('/admin/dashboard')` after login).

---

## 🎨 Design Questions

### Q32 — Why TailwindCSS over Bootstrap or plain CSS?

**A:** TailwindCSS is a **utility-first** framework: instead of predefined components (like Bootstrap), it offers low-level classes (`flex`, `p-4`, `text-red-500`...). Benefits: no unused CSS (automatic purge), full customization, no style conflicts, and faster development. BH Bank's visual identity (red `#C8102E`, deep blue `#1a2035`, gold `#C9A24B`) is defined in `tailwind.config.js`.

---

### Q33 — Why Framer Motion for animations?

**A:** **Framer Motion** allows declaring animations directly in JSX with properties like `initial`, `animate`, `exit`. This simplifies page transitions, modal appearances, and loading animations without writing complex CSS or manual keyframes.

---

## 🔒 Security Questions

### Q34 — What security mechanisms are in place?

**A:**

| Mechanism | Implementation |
|---|---|
| Hashed passwords | PBKDF2 via Django (automatic) |
| Signed JWT tokens | HMAC-SHA256 |
| Brute-force protection | 15min lockout after 5 failures |
| Temporary token expiry | Login refused after 24h |
| Restrictive CORS | Only `localhost:5173` allowed |
| Environment variables | Secrets never in source code |
| Single-use tokens | PasswordResetToken marked `used_at` |
| Role-based access control | Each endpoint checks the role |

---

### Q35 — How does JWT guarantee data hasn't been tampered with?

**A:** The JWT is signed with a **secret key** (Django `SECRET_KEY`) via HMAC-SHA256. The signature covers both the header AND the payload. If someone modifies the payload (e.g., changes their role from `client` to `admin`), the signature won't match and the server will reject the token with `401 Invalid token`. The payload is not encrypted (base64-encoded) but it is tamper-proof.

---

### Q36 — Are temporary passwords secure?

**A:** Yes. They are generated with `secrets.choice()` (cryptographically secure, unlike `random`), must contain an uppercase letter, a digit, and a special character, are hashed before DB storage, and expire after 24 hours. After use (password change), `temp_password_expires_at` is reset to `null`.

---

## 🚀 Deployment Questions

### Q37 — How to deploy BankReco to production?

**A:**
1. **Database**: Switch from SQLite to PostgreSQL (`USE_POSTGRESQL=True`)
2. **Server**: Gunicorn (WSGI) behind Nginx
3. **Frontend**: `npm run build` → static files served by Nginx
4. **HTTPS**: SSL certificate (Let's Encrypt)
5. **Environment variables**: Production `.env` with `DEBUG=False`
6. **Migrations**: `python manage.py migrate` on the server

---

### Q38 — Why use SQLite in development if PostgreSQL is used in production?

**A:** SQLite is a local file, no installation required, perfect for rapid development. Django ORM completely abstracts the difference between SQLite and PostgreSQL — the same Python code works with both. In production, PostgreSQL is necessary for its performance, robustness to concurrent access, and advanced features.

---

## 📊 Feature Questions

### Q39 — How does a client get their recommendations?

**A:**
1. The client completes the **financial questionnaire** (4-step wizard)
2. Data is sent to the backend via `POST /api/recommendations/generate/`
3. The backend runs the profile through the ML pipeline:
   - K-Means → determines the client's segment
   - Cosine similarity → calculates each active product's score
4. The N best products are saved to DB as `Recommendation`
5. The client sees their recommendations in the dashboard, sorted by score

---

### Q40 — What happens when a client accepts/rejects a recommendation?

**A:** The client sends `POST /api/recommendations/{id}/feedback/` with `{ statut: 'accepted'|'rejected', comment: '...' }`. The backend updates the `statut` and `feedback_comment` fields of the recommendation. This information is visible to the advisor in `AdvisorClientDetail`. It can also be used to refine the ML model (continuous improvement).

---

### Q41 — How does the audit log work?

**A:** Every sensitive admin action (creating a user, deleting them, changing their role, enabling/disabling a product) automatically creates an `AuditLog` record with: the admin who acted, the action performed, the target, and the timestamp. This allows tracing all admin activity and identifying malicious or accidental actions.

---

### Q42 — What is the `must_change_password` field and when is it used?

**A:** `must_change_password = True` is set in two cases:
1. When an **admin creates a user** (the password is temporary)
2. When a user uses the **"Forgot Password"** feature

During login, if this flag is `True`, the frontend automatically redirects to `/change-password` before any access. After successful change, the flag returns to `False`.

---

## 🔧 Missing Features Questions

### Q43 — What important features are still missing?

**A:** The 17 identified missing features are:
- **Admin**: CSV/Excel export, dashboard auto-refresh, date/admin filters in audit, bulk actions, IP login history
- **Advisor**: CRM notes, incomplete profile alerts, manual recommendation, client PDF report
- **Client**: Product comparator, financial simulator, product PDF sheet, profile radar chart
- **Global**: Emails on recommendation feedback, 2FA/OTP, PWA

---

### Q44 — Why wasn't 2FA implemented?

**A:** 2FA requires an additional library (`pyotp`), a new field in the `User` model (`otp_secret`), two new API endpoints, and a dedicated frontend page. Within the scope of the final year project, the priority was to deliver the core business features and the ML engine. 2FA is identified as a future improvement.

---

### Q45 — Why not use a single codebase (monorepo)?

**A:** Frontend/backend separation offers better **maintainability**: front and back teams can work independently, deploy separately, and use technologies suited to each layer. The Django backend can also expose its APIs to other clients (mobile application, internal tools) without modification.

---

## 🧪 Testing Questions

### Q46 — Are there unit or integration tests?

**A:** The project has the structure for Django tests (`manage.py test`) but tests weren't written within the scope of the final year project (time constraints). A future improvement would be to write unit tests for API views, serializers, and the ML pipeline, as well as integration tests with `pytest-django`.

---

### Q47 — How to manually test the APIs?

**A:** Three options:
1. **Swagger UI**: `http://localhost:8000/api/docs/` — graphical interface, "Authorize" button for JWT
2. **Postman**: Create a collection with endpoints, add `Authorization: Bearer <token>`
3. **curl**: `curl -H "Authorization: Bearer <token>" http://localhost:8000/api/products/`

---

## 📚 Technical Choice Questions

### Q48 — Why K-Means and not another ML algorithm?

**A:** K-Means was chosen for its **simplicity, execution speed, and interpretability**. Alternatives like DBSCAN (no need to specify k) or neural networks would have been oversized for this context. K-Means produces clear and interpretable clusters (each segment has a centroid with explainable average characteristics).

---

### Q49 — Why cosine similarity and not Euclidean distance for scoring?

**A:** **Euclidean distance** is sensitive to vector magnitude. If a product has amounts in thousands of TND and a client profile has income in hundreds, the distance would be biased. **Cosine similarity** only measures the **angle** between vectors (direction, not magnitude), which is more relevant for measuring compatibility between a profile and a product.

---

### Q50 — What future improvements would you make to the ML model?

**A:**
- **Reinforcement learning**: use feedbacks (accepted/rejected) to retrain the model
- **Collaborative filtering**: recommend products appreciated by similar clients
- **Supervised model**: if historical purchase data is available, use Random Forest or XGBoost
- **Explainability**: explain to the client *why* a product is recommended (SHAP values)
- **A/B testing**: compare different scoring algorithms

---

*FAQ generated on 2026-06-06 · BankReco Final Year Project · BH Bank Tunisia*
