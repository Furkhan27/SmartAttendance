# Smart Attendance System

A modern, AI-powered attendance management system with face recognition capabilities.

## Features

### Core Features

- **Face Recognition**: Register students using camera or uploaded images
- **Real-time Attendance**: Mark attendance using live camera feed
- **Admin Dashboard**: Comprehensive analytics and management tools
- **Student Portal**: Individual attendance tracking and statistics
- **Export Options**: Excel and PDF export functionality

###  New Features

- **Image Upload**: Upload student photos for face registration
- **Batch Recognition**: Recognize multiple faces in a single image
- **Modern UI**: Beautiful, responsive design with animations
- **Real-time Updates**: Live data refresh and notifications
- **Mobile Friendly**: Optimized for all device sizes
- **Notifications**: Notify absentees and low attendance students 


## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python app.py
```

3. Open your browser and navigate to `http://localhost:5000`

## Usage

### Admin Login

- Username: admin
- Password: admin

### Student Login

- Use your roll number as the password

### Admin Features

1. **Register Students**: Use camera or upload images
2. **Take Attendance**: Start live camera session
3. **View Dashboard**: Comprehensive analytics
4. **Export Data**: Generate Excel/PDF reports

### Student Features

1. **View Attendance**: Check your attendance records
2. **Statistics**: See attendance percentage and trends
3. **Real-time Updates**: Data refreshes automatically

## Technical Details

### Dependencies

- Flask: Web framework
- OpenCV: Computer vision
- face_recognition: Face detection and recognition
- Pandas: Data manipulation
- Chart.js: Data visualization
- SweetAlert2: User notifications

### File Structure
```
smart_attendance/

├── app.py                 # Main Flask application
├── capture.py            # Camera face capture
├── attendance.py         # Live attendance marking
├── requirements.txt      # Python dependencies
├── templates/            # HTML templates
├── students/            # Student photos and data
├── attendance_data/     # Attendance records
└── uploads/             # Temporary file uploads
```

## API Endpoints

- `POST /upload_face`: Upload and register student face
- `POST /recognize_faces`: Recognize faces in uploaded image
- `GET /get_attendance_json`: Get attendance data as JSON
- `GET /export/excel`: Export attendance to Excel
- `GET /export/pdf`: Export attendance to PDF

## Browser Compatibility

- Chrome (recommended)
- Firefox
- Safari
- Edge

## Troubleshooting

1. **Camera not working**: Ensure camera permissions are granted
2. **Face not recognized**: Try better lighting and clear face visibility
3. **Upload errors**: Check file size (max 16MB) and format (PNG, JPG, JPEG, GIF)

## SupportAuthor

For issues or questions, please check the console logs for error messages.


Author:Mohammed Furqan Siddiq