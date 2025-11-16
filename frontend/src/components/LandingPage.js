import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Container, Box, Typography, Button, Paper, Stack } from '@mui/material';

const LandingPage = () => {
  const navigate = useNavigate();

  return (
    <Container maxWidth="md" sx={{ mt: 8, mb: 4 }}>
      <Paper elevation={3} sx={{ p: 6, textAlign: 'center' }}>
        <Typography variant="h3" gutterBottom>
          Teacher / Faculty Feedback
        </Typography>
        <Typography variant="body1" color="text.secondary" gutterBottom>
          Choose how you want to use the system.
        </Typography>

        <Box mt={6}>
          <Stack
            direction={{ xs: 'column', sm: 'row' }}
            spacing={3}
            justifyContent="center"
            alignItems="center"
          >
            <Button
              variant="contained"
              color="primary"
              size="large"
              onClick={() => navigate('/feedback')}
              sx={{ minWidth: 220 }}
            >
              Give Feedback as Student
            </Button>

            <Button
              variant="outlined"
              color="secondary"
              size="large"
              onClick={() => navigate('/login')}
              sx={{ minWidth: 220 }}
            >
              Admin Login
            </Button>
          </Stack>
        </Box>

        <Box mt={4}>
          <Typography variant="caption" color="text.secondary">
            Students do not need an account. Admins can log in to manage faculty and view feedback.
          </Typography>
        </Box>
      </Paper>
    </Container>
  );
};

export default LandingPage;
