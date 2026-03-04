import React, { useState, useEffect } from 'react';
import { useLocation } from 'react-router-dom';
import Box from '@mui/joy/Box';
import {
  Paper,
  Typography,
  TextField,
  Button,
  Grid,
  Chip,
  CircularProgress,
  ListItem,
  ListItemText,
  ListItemIcon,
  Card,
  CardActionArea
} from '@mui/material';
import EventAvailableIcon from '@mui/icons-material/EventAvailable';
import axios from 'axios';
import { format } from 'date-fns';
import toast from 'react-hot-toast';

const SmartScheduler = () => {
  const location = useLocation();
  const [title, setTitle] = useState('');
  const [attendees, setAttendees] = useState([]);
  const [newAttendee, setNewAttendee] = useState('');
  const [duration, setDuration] = useState(30);
  const [loading, setLoading] = useState(false);
  const [suggestedTimes, setSuggestedTimes] = useState([]);
  const [findingTimes, setFindingTimes] = useState(false);
  const [selectedTime, setSelectedTime] = useState(null);

  useEffect(() => {
    if (location.state && location.state.parsedDetails) {
      const { title, attendees, duration_minutes } = location.state.parsedDetails;
      if (title) setTitle(title);
      if (attendees) setAttendees(attendees);
      if (duration_minutes) setDuration(duration_minutes);
      toast.success("Meeting details have been pre-filled!");
    }
  }, [location.state]);

  const handleAddAttendee = () => {
    if (newAttendee && !attendees.includes(newAttendee)) {
      setAttendees([...attendees, newAttendee]);
      setNewAttendee('');
    }
  };

  const handleRemoveAttendee = (attendee) => {
    setAttendees(attendees.filter((a) => a !== attendee));
  };

  const handleFindTimes = async () => {
    if (attendees.length === 0) {
      toast.error('Please add at least one attendee.');
      return;
    }
    setFindingTimes(true);
    setSelectedTime(null);
    setSuggestedTimes([]);
    const toastId = toast.loading('Finding optimal times...');
    try {
      const response = await axios.post('http://localhost:8000/api/predict-times', {
        attendees,
        duration_minutes: duration,
      });
      setSuggestedTimes(response.data);
      toast.success('Found some great times!', { id: toastId });
      if (response.data.length === 0) {
        toast.error('No overlapping free times found.', { id: toastId });
      }
    } catch (err) {
      const errorMessage = err.response?.data?.detail || 'Could not find optimal times.';
      toast.error(errorMessage, { id: toastId });
    } finally {
      setFindingTimes(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!selectedTime) {
      toast.error("Please find and select a time slot before sending the invite.");
      return;
    }
    setLoading(true);
    const toastId = toast.loading('Scheduling the meeting...');
    try {
      await axios.post('http://localhost:8000/api/schedule-meeting', {
        title,
        attendees,
        duration_minutes: duration,
        preferred_times: [selectedTime]
      });
      toast.success('Meeting invite sent successfully!', { id: toastId });
      // Reset form
      setTitle('');
      setAttendees([]);
      setDuration(30);
      setSuggestedTimes([]);
      setSelectedTime(null);
    } catch (err) {
      const errorMessage = err.response?.data?.detail || 'An error occurred.';
      toast.error(errorMessage, { id: toastId });
    } finally {
      setLoading(false);
    }
  };

  return (
    <Paper sx={{ p: 3 }}>
      <Typography variant="h5" gutterBottom>
        Smart Meeting Scheduler
      </Typography>

      <Grid container spacing={3}>
        {/* Left side: Meeting Details */}
        <Grid item xs={12} md={6}>
          <Typography variant="h6">1. Meeting Details</Typography>
          <Box component="form" onSubmit={handleSubmit} sx={{ mt: 2 }}>
            <Grid container spacing={2}>
              <Grid item xs={12}>
                <TextField
                  fullWidth
                  label="Meeting Title"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  required
                />
              </Grid>

              <Grid item xs={12}>
                <Box sx={{ display: 'flex', gap: 1, mb: 1 }}>
                  <TextField
                    fullWidth
                    label="Attendee Email"
                    value={newAttendee}
                    onChange={(e) => setNewAttendee(e.target.value)}
                    type="email"
                  />
                  <Button variant="contained" onClick={handleAddAttendee} disabled={!newAttendee}>
                    Add
                  </Button>
                </Box>
                <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
                  {attendees.map((attendee) => (
                    <Chip key={attendee} label={attendee} onDelete={() => handleRemoveAttendee(attendee)} />
                  ))}
                </Box>
              </Grid>

              <Grid item xs={12}>
                <TextField
                  fullWidth
                  label="Duration (minutes)"
                  type="number"
                  value={duration}
                  onChange={(e) => setDuration(parseInt(e.target.value))}
                  required
                  inputProps={{ min: 15, step: 15 }}
                />
              </Grid>

              <Grid item xs={12}>
                <Button type="submit" variant="contained" color="primary" disabled={loading || !title || attendees.length === 0} sx={{ mt: 2 }}>
                  {loading ? <CircularProgress size={24} /> : 'Send Invite'}
                </Button>
              </Grid>
            </Grid>
          </Box>
        </Grid>

        {/* Right side: Time Suggestions */}
        <Grid item xs={12} md={6}>
          <Typography variant="h6">2. Find Best Times</Typography>
          <Box sx={{ mt: 2 }}>
            <Button
              variant="contained"
              onClick={handleFindTimes}
              disabled={findingTimes || attendees.length === 0}
            >
              {findingTimes ? <CircularProgress size={24} /> : 'Find AI Suggested Times'}
            </Button>
          </Box>
          {suggestedTimes.length > 0 && (
            <Box sx={{ mt: 2 }}>
              <Typography variant="subtitle1" gutterBottom>
                Select a time to schedule:
              </Typography>
              <Grid container spacing={1}>
                {suggestedTimes.map((time) => (
                  <Grid item xs={12} sm={6} key={time}>
                    <Card 
                      variant="outlined"
                      sx={{
                        borderColor: selectedTime === time ? 'primary.main' : 'divider',
                        borderWidth: 2,
                        backgroundColor: selectedTime === time ? 'action.selected' : 'transparent',
                      }}
                    >
                      <CardActionArea onClick={() => setSelectedTime(time)}>
                        <ListItem>
                          <ListItemIcon>
                            <EventAvailableIcon color={selectedTime === time ? 'primary' : 'inherit'} />
                          </ListItemIcon>
                          <ListItemText 
                            primary={format(new Date(time), 'EEE, MMM d')}
                            secondary={format(new Date(time), 'h:mm a')}
                          />
                        </ListItem>
                      </CardActionArea>
                    </Card>
                  </Grid>
                ))}
              </Grid>
            </Box>
          )}
        </Grid>
      </Grid>
    </Paper>
  );
};

export default SmartScheduler; 