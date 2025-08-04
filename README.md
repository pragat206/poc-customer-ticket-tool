# CRM Ticketing System

A professional, secure, and feature-rich CRM and ticketing system designed for laptop rental businesses. Built with modern technologies and best practices for enterprise-grade applications.

## 🚀 Features

### Core Functionality
- **User Management**: Customer registration, admin accounts, technician roles
- **Ticket System**: Create, track, and manage support tickets
- **Laptop Management**: Track rental laptops and their status
- **Real-time Updates**: Live status tracking and notifications
- **Analytics Dashboard**: Comprehensive reporting and insights

### Security Features
- **JWT Authentication**: Secure token-based authentication
- **Role-based Access Control**: Admin, technician, and customer roles
- **Input Validation**: Comprehensive server-side validation
- **CORS Protection**: Secure cross-origin resource sharing
- **SQL Injection Protection**: Parameterized queries
- **XSS Protection**: Content Security Policy headers

### Professional UI/UX
- **Modern Design**: Clean, professional interface
- **Responsive Layout**: Works on all devices
- **Real-time Feedback**: Toast notifications and loading states
- **Accessibility**: WCAG compliant design
- **Performance**: Optimized for speed and efficiency

## 🛠 Technology Stack

### Backend
- **FastAPI**: Modern, fast web framework for building APIs
- **PostgreSQL**: Robust relational database
- **SQLAlchemy**: Python SQL toolkit and ORM
- **Alembic**: Database migration tool
- **Redis**: Caching and session management
- **JWT**: JSON Web Token authentication
- **Pydantic**: Data validation and settings management

### Frontend
- **React 18**: Modern JavaScript library for building user interfaces
- **React Router**: Client-side routing
- **React Query**: Server state management
- **Tailwind CSS**: Utility-first CSS framework
- **Heroicons**: Beautiful hand-crafted SVG icons
- **React Hook Form**: Performant forms with easy validation

### DevOps
- **Docker**: Containerization for easy deployment
- **Docker Compose**: Multi-container application orchestration
- **Nginx**: Reverse proxy and static file serving

## 📋 Prerequisites

- Docker and Docker Compose
- Node.js 18+ (for development)
- Python 3.11+ (for development)

## 🚀 Quick Start

### Using Docker (Recommended)

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd crm-ticketing-system
   ```

2. **Start the application**
   ```bash
   docker-compose up -d
   ```

3. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

### Manual Setup

1. **Backend Setup**
   ```bash
   cd backend
   pip install -r requirements.txt
   
   # Set environment variables
   export DATABASE_URL="postgresql://crm_user:secure_password_123@localhost:5432/crm_tickets"
   export SECRET_KEY="your-super-secret-key-change-in-production"
   
   # Run migrations
   alembic upgrade head
   
   # Start the server
   uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```

2. **Frontend Setup**
   ```bash
   cd frontend
   npm install
   npm start
   ```

## 👥 User Roles

### Customer
- Register and manage profile
- Create support tickets
- Track ticket status
- View ticket history

### Technician
- View assigned tickets
- Update ticket status
- Add internal notes
- Mark tickets as resolved

### Admin
- Full system access
- Manage users and roles
- Manage laptop inventory
- View analytics and reports
- Assign tickets to technicians

## 🔐 Security Features

### Authentication & Authorization
- JWT-based authentication with secure token storage
- Role-based access control (RBAC)
- Password hashing with bcrypt
- Token expiration and refresh mechanisms

### Data Protection
- Input sanitization and validation
- SQL injection prevention
- XSS protection
- CSRF protection
- Secure headers implementation

### API Security
- Rate limiting
- Request validation
- Error handling without information disclosure
- Secure CORS configuration

## 📊 Database Schema

### Users Table
- User authentication and profile information
- Role-based permissions
- Account status tracking

### Tickets Table
- Ticket creation and tracking
- Status management
- Priority and category classification
- Assignment and resolution tracking

### Laptops Table
- Inventory management
- Rental status tracking
- Customer assignment
- Maintenance records

## 🎨 UI Components

### Design System
- Consistent color palette
- Typography hierarchy
- Component library
- Responsive design patterns

### Key Components
- **Navigation**: Sidebar with role-based menu
- **Forms**: Validated input components
- **Cards**: Information display containers
- **Tables**: Data presentation
- **Modals**: Interactive dialogs
- **Notifications**: Toast messages

## 📈 Analytics & Reporting

### Dashboard Metrics
- Ticket statistics by status
- User activity tracking
- System performance metrics
- Real-time updates

### Admin Analytics
- Ticket creation trends
- Resolution time analysis
- User engagement metrics
- System health monitoring

## 🔧 Configuration

### Environment Variables

#### Backend
```bash
DATABASE_URL=postgresql://user:password@host:port/database
SECRET_KEY=your-super-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REDIS_URL=redis://localhost:6379
```

#### Frontend
```bash
REACT_APP_API_URL=http://localhost:8000/api/v1
```

## 🚀 Deployment

### Production Deployment

1. **Environment Setup**
   ```bash
   # Set production environment variables
   export DATABASE_URL="your-production-database-url"
   export SECRET_KEY="your-production-secret-key"
   export REDIS_URL="your-production-redis-url"
   ```

2. **Build and Deploy**
   ```bash
   # Build frontend
   cd frontend
   npm run build
   
   # Deploy with Docker
   docker-compose -f docker-compose.prod.yml up -d
   ```

### Security Checklist
- [ ] Change default passwords
- [ ] Configure SSL/TLS certificates
- [ ] Set up proper firewall rules
- [ ] Enable database encryption
- [ ] Configure backup strategies
- [ ] Set up monitoring and logging

## 🧪 Testing

### Backend Testing
```bash
cd backend
pytest tests/
```

### Frontend Testing
```bash
cd frontend
npm test
```

## 📝 API Documentation

The API documentation is available at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Key Endpoints

#### Authentication
- `POST /api/v1/auth/register` - User registration
- `POST /api/v1/auth/login` - User login

#### Tickets
- `GET /api/v1/tickets` - List tickets
- `POST /api/v1/tickets` - Create ticket
- `GET /api/v1/tickets/{id}` - Get ticket details
- `PUT /api/v1/tickets/{id}` - Update ticket
- `PATCH /api/v1/tickets/{id}/status` - Update ticket status

#### Users
- `GET /api/v1/users/me` - Get current user profile
- `PUT /api/v1/users/me` - Update profile

#### Admin
- `GET /api/v1/admin/dashboard` - Admin dashboard
- `GET /api/v1/admin/analytics/tickets` - Ticket analytics
- `GET /api/v1/admin/system/health` - System health

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Contact the development team
- Check the documentation at `/docs`

## 🔄 Version History

- **v1.0.0**: Initial release with core CRM functionality
- Complete user management system
- Full ticket lifecycle management
- Professional admin dashboard
- Secure authentication system

---

**Built with ❤️ by a team of experienced developers**
