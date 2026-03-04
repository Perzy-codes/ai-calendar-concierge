import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import Box from '@mui/joy/Box';
import {
  Paper,
  Typography,
  Grid,
  Alert,
  Skeleton,
  TextField,
  Button,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
} from '@mui/material';
import {
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';
import EventIcon from '@mui/icons-material/Event';
import axios from 'axios';
import { format } from 'date-fns';
import toast from 'react-hot-toast';

const COLORS = {
  completed: '#82ca9d',
  pending: '#ffc658',
  cancelled: '#ff8042',
};

const Dashboard = () => {
  const [meetings, setMeetings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [nlRequest, setNlRequest] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    const fetchMeetings = async () => {
      try {
        const response = await axios.get('http://localhost:8000/api/meetings');
        setMeetings(response.data);
      } catch (err) {
        setError('Failed to fetch meeting data for the dashboard.');
      } finally {
        setLoading(false);
      }
    };
    fetchMeetings();
  }, []);

  const handleNLSubmit = async (e) => {
    e.preventDefault();
    if (!nlRequest.trim()) {
      toast.error("Please enter a request.");
      return;
    }
    const toastId = toast.loading('Parsing your request...');
    try {
      const response = await axios.post('http://localhost:8000/api/parse-request', { text: nlRequest });
      toast.success('Request parsed! Taking you to the scheduler.', { id: toastId });
      // Navigate to scheduler and pass the details
      navigate('/schedule', { state: { parsedDetails: response.data } });
    } catch (err) {
      const errorMessage = err.response?.data?.detail || 'Could not understand the request.';
      toast.error(errorMessage, { id: toastId });
    }
  };

  const getMeetingStatusData = () => {
    if (!meetings.length) return [];
    const statusCounts = meetings.reduce((acc, meeting) => {
      const { status } = meeting;
      acc[status] = (acc[status] || 0) + 1;
      return acc;
    }, {});
    return Object.entries(statusCounts).map(([name, value]) => ({ name, value }));
  };

  const getRecentMeetings = () => {
    return meetings
      .sort((a, b) => new Date(b.created_at || 0) - new Date(a.created_at || 0)) // Assuming a created_at field
      .slice(0, 5);
  };

  const getMeetingFrequencyData = () => {
    if (!meetings.length) return [];
    const countsByDay = meetings.reduce((acc, meeting) => {
      if (meeting.status === 'completed' && meeting.start_time) {
        const day = format(new Date(meeting.start_time), 'yyyy-MM-dd');
        acc[day] = (acc[day] || 0) + 1;
      }
      return acc;
    }, {});

    return Object.entries(countsByDay)
      .map(([date, count]) => ({ date, count }))
      .sort((a, b) => new Date(a.date) - new Date(b.date));
  };

  if (loading) {
    return (
      <Grid container spacing={3}>
        <Grid item xs={12}>
          <Typography variant="h4" gutterBottom>
            <Skeleton width="40%" />
          </Typography>
        </Grid>
        <Grid item xs={12} md={8}>
          <Paper sx={{ p: 2, height: 300 }}>
            <Skeleton variant="rectangular" width="100%" height="100%" />
          </Paper>
        </Grid>
        <Grid item xs={12} md={4}>
          <Paper sx={{ p: 2, height: 300 }}>
            <Skeleton variant="rectangular" width="100%" height="100%" />
          </Paper>
        </Grid>
      </Grid>
    );
  }

  if (error) {
    return <Alert severity="error">{error}</Alert>;
  }

  return (
    <Grid container spacing={3}>
      <Grid item xs={12}>
        <Typography variant="h4" gutterBottom>
          Meeting Dashboard
        </Typography>
      </Grid>
      <Grid item xs={12}>
        <Paper sx={{ p: 2 }}>
            <Typography variant="h6" gutterBottom>Create with AI</Typography>
            <Box component="form" onSubmit={handleNLSubmit} sx={{ display: 'flex', gap: 1 }}>
                <TextField 
                    fullWidth
                    label="e.g., Plan a 30 min review with bob@example.com tomorrow"
                    value={nlRequest}
                    onChange={(e) => setNlRequest(e.target.value)}
                />
                <Button type="submit" variant="contained">Create</Button>
            </Box>
        </Paper>
      </Grid>
      <Grid item xs={12} md={8}>
        <Paper sx={{ p: 2, height: 300 }}>
          <Typography variant="h6" gutterBottom>
            Meeting Frequency
          </Typography>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={getMeetingFrequencyData()}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" />
              <YAxis allowDecimals={false} />
              <Tooltip />
              <Legend />
              <Bar dataKey="count" fill="#8884d8" name="Meetings" />
            </BarChart>
          </ResponsiveContainer>
        </Paper>
      </Grid>
      <Grid item xs={12} md={4}>
        <Paper sx={{ p: 2, height: 300 }}>
            <Typography variant="h6" gutterBottom>
                Meeting Status
            </Typography>
            <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                    <Pie data={getMeetingStatusData()} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={80} label>
                        {getMeetingStatusData().map((entry, index) => (
                            <Cell key={`cell-${index}`} fill={COLORS[entry.name] || '#8884d8'} />
                        ))}
                    </Pie>
                    <Tooltip />
                    <Legend />
                </PieChart>
            </ResponsiveContainer>
        </Paper>
      </Grid>
      <Grid item xs={12}>
        <Paper sx={{ p: 2 }}>
            <Typography variant="h6" gutterBottom>Recent Activity</Typography>
            <List>
                {getRecentMeetings().map((meeting) => (
                    <ListItem key={meeting.id}>
                        <ListItemIcon><EventIcon /></ListItemIcon>
                        <ListItemText 
                            primary={`Meeting "${meeting.title}" was created.`}
                            secondary={`Status: ${meeting.status}`}
                        />
                    </ListItem>
                ))}
            </List>
        </Paper>
      </Grid>
    </Grid>
  );
};

export default Dashboard; 