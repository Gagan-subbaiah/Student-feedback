import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { Box, TextField, MenuItem, Button, Rating } from '@mui/material';
import { toast } from 'react-toastify';

const FeedbackForm = ({ onSubmitted }) => {
  const [teachers, setTeachers] = useState([]);
  const [teacherId, setTeacherId] = useState('');
  const [rating, setRating] = useState(0);
  const [comments, setComments] = useState('');
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    const loadTeachers = async () => {
      try {
        const res = await axios.get('http://localhost:5000/api/teachers');
        setTeachers(res.data || []);
      } catch (err) {
        console.error('Failed to load teachers', err);
        toast.error('Failed to load faculty list');
      }
    };

    loadTeachers();
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!teacherId || !rating) {
      toast.error('Please select a faculty and rating');
      return;
    }

    setSubmitting(true);
    try {
      await axios.post('http://localhost:5000/api/feedback', {
        teacher_id: teacherId,
        rating,
        comments,
      });
      toast.success('Feedback submitted');
      setRating(0);
      setTeacherId('');
      setComments('');
      if (onSubmitted) onSubmitted();
    } catch (err) {
      console.error('Failed to submit feedback', err);
      toast.error(err.response?.data?.message || 'Failed to submit feedback');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <Box component="form" onSubmit={handleSubmit} sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
      <TextField
        select
        label="Faculty"
        value={teacherId}
        onChange={(e) => setTeacherId(e.target.value)}
        fullWidth
        required
      >
        {teachers.map((t) => (
          <MenuItem key={t.id} value={t.id}>
            {t.username} ({t.email})
          </MenuItem>
        ))}
      </TextField>

      <Box display="flex" alignItems="center" gap={2}>
        <span>Rating:</span>
        <Rating
          name="rating"
          value={rating}
          onChange={(_, value) => setRating(value || 0)}
        />
      </Box>

      <TextField
        label="Comments"
        value={comments}
        onChange={(e) => setComments(e.target.value)}
        fullWidth
        multiline
        rows={3}
      />

      <Button type="submit" variant="contained" disabled={submitting}>
        {submitting ? 'Submitting...' : 'Submit Feedback'}
      </Button>
    </Box>
  );
};

export default FeedbackForm;
