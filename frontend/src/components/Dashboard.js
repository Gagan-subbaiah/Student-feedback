import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import {
  Container,
  Typography,
  Box,
  Button,
  List,
  ListItem,
  ListItemText,
} from '@mui/material';
import FeedbackForm from './FeedbackForm';

const Dashboard = () => {
  const { user, logout } = useAuth();
  const [feedbacks, setFeedbacks] = useState([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  const loadFeedbacks = async () => {
    try {
      const res = await axios.get('http://localhost:5000/api/feedback');
      setFeedbacks(res.data || []);
    } catch (err) {
      console.error('Failed to load feedbacks', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadFeedbacks();
  }, []);

  const handleLogout = () => {
    logout();
    navigate('/login', { replace: true });
  };

  return (
    <Container maxWidth="md" sx={{ mt: 4 }}>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h4">Welcome, {user?.username}</Typography>
        <Button variant="outlined" color="secondary" onClick={handleLogout}>
          Logout
        </Button>
      </Box>

      <Typography variant="subtitle1" gutterBottom>
        Role: {user?.is_admin ? 'Admin' : user?.is_teacher ? 'Teacher' : 'Student'}
      </Typography>

      {!user?.is_teacher && !user?.is_admin && (
        <Box mt={4}>
          <Typography variant="h6" gutterBottom>
            Give feedback to a faculty
          </Typography>
          <FeedbackForm onSubmitted={loadFeedbacks} />
        </Box>
      )}

      <Box mt={4}>
        <Typography variant="h6" gutterBottom>
          Your feedback
        </Typography>
        {loading ? (
          <Typography>Loading...</Typography>
        ) : feedbacks.length === 0 ? (
          <Typography>No feedback yet.</Typography>
        ) : (
          <List>
            {feedbacks.map((fb) => (
              <ListItem key={fb.id} divider>
                <ListItemText
                  primary={`Rating: ${fb.rating} / 5`}
                  secondary={`Teacher: ${fb.teacher_name || 'Unknown'} | Comments: ${
                    fb.comments || 'No comments'
                  }`}
                />
              </ListItem>
            ))}
          </List>
        )}
      </Box>
    </Container>
  );
};

export default Dashboard;
