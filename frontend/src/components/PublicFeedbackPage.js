import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Container, Box, Typography, Paper, Button } from '@mui/material';
import FeedbackForm from './FeedbackForm';

const PublicFeedbackPage = () => {
  const navigate = useNavigate();

  return (
    <Container maxWidth="md" sx={{ mt: 4, mb: 4 }}>
      <Paper sx={{ p: 4 }} elevation={3}>
        <Typography variant="h4" gutterBottom align="center">
          Faculty Feedback
        </Typography>
        <Typography variant="body1" gutterBottom align="center">
          Please select a faculty member and share your feedback. No login is required.
        </Typography>
        <Box mt={2} mb={2} display="flex" justifyContent="flex-start">
          <Button variant="outlined" onClick={() => navigate(-1)}>
            Back
          </Button>
        </Box>
        <Box mt={4}>
          <FeedbackForm />
        </Box>
        <Box mt={4} textAlign="center">
          <Typography variant="body2" color="text.secondary">
            Admins can log in at the /login page to manage faculty and view feedback.
          </Typography>
        </Box>
      </Paper>
    </Container>
  );
};

export default PublicFeedbackPage;
