# Lake Holon Portal

A comprehensive web-based booking system for Lake Holon tourism activities built with Flask.

## Features

### User Features
- **User Registration & Authentication**: Secure login system with password hashing
- **Activity Booking**: Book various activities like trekking, camping, and lake viewing
- **AI Recommendations**: Get personalized activity recommendations based on preferences
- **User Dashboard**: View booking history and available activities

### Admin Features
- **Admin Dashboard**: Manage all bookings and users
- **Booking Management**: Confirm, cancel, and view booking details
- **Real-time Updates**: AJAX-powered booking status updates
- **Statistics**: View booking statistics and analytics

## Activities Available
1. **Trekking via Salacafe Trail** - 4-6 hours, moderate difficulty
2. **Camping at Lake Holon** - Overnight stay with tent provided
3. **Lake Viewing and Photography** - Best lighting during golden hours
4. **Full Experience Package** - 2-day comprehensive adventure
5. **Short Trek and Picnic** - Family-friendly option

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup Instructions

1. **Clone or download the project files**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   python app.py
   ```

4. **Access the application**:
   Open your web browser and go to `http://localhost:5000`

## Default Admin Account

To access admin features, you'll need to create an admin account manually through the database or modify the registration process. The system creates regular 'tourist' accounts by default.

## Database Structure

### Users Table
- `id` - Primary key
- `username` - Unique username
- `password` - Hashed password
- `role` - User role (admin/tourist)
- `created_at` - Account creation timestamp

### Bookings Table
- `id` - Primary key
- `user_id` - Foreign key to users table
- `activity` - Type of activity booked
- `date` - Booking date
- `participants` - Number of participants
- `notes` - Special requirements or notes
- `status` - Booking status (pending/confirmed/cancelled)
- `created_at` - Booking creation timestamp

## Security Features

- **Password Hashing**: Uses Werkzeug's secure password hashing
- **Session Management**: Secure session handling with Flask
- **Input Validation**: Form validation for user inputs
- **SQL Injection Prevention**: Parameterized queries
- **Access Control**: Role-based access control for admin features

## Technology Stack

- **Backend**: Flask (Python web framework)
- **Database**: SQLite (lightweight, file-based)
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Security**: Werkzeug for password hashing

## API Endpoints

### Public Routes
- `GET /` - Redirects to login
- `GET/POST /login` - User authentication
- `GET/POST /register` - User registration

### Protected Routes (Require Login)
- `GET /dashboard` - User dashboard
- `GET/POST /book` - Activity booking
- `POST /recommend` - AI recommendations
- `GET /logout` - User logout

### Admin Routes (Require Admin Role)
- `GET /admin` - Admin dashboard
- `POST /admin/confirm/<booking_id>` - Confirm booking
- `POST /admin/cancel/<booking_id>` - Cancel booking

## Usage Guide

### For Tourists
1. Register for an account
2. Login to your dashboard
3. Browse available activities
4. Book your preferred activities
5. Get AI recommendations based on your preferences

### For Administrators
1. Access admin dashboard with admin credentials
2. View all booking requests
3. Confirm or cancel bookings
4. Monitor booking statistics
5. Manage user accounts

## Future Enhancements

- Email notifications for booking confirmations
- Payment integration
- Advanced analytics and reporting
- Mobile app version
- Multi-language support
- Weather integration for activity planning
- Review and rating system

## Contributing

Feel free to contribute to this project by:
- Reporting bugs
- Suggesting new features
- Improving documentation
- Submitting pull requests

## License

This project is open-source and available under the MIT License.

## Support

For support or questions, please create an issue in the project repository or contact the development team.

---

**Note**: This is a demonstration project for educational purposes. For production use, additional security measures and testing are recommended.
