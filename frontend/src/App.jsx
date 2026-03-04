import React, { useState, useMemo } from 'react';
import { BrowserRouter as Router, Routes, Route, Link as RouterLink } from 'react-router-dom';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import Box from '@mui/material/Box';
import { CssVarsProvider } from '@mui/joy/styles';
import { List, ListItem, ListItemButton, ListItemIcon, ListItemText, AppBar, Toolbar, Typography, IconButton, Button } from '@mui/material';
import Brightness4Icon from '@mui/icons-material/Brightness4';
import Brightness7Icon from '@mui/icons-material/Brightness7';
import DashboardIcon from '@mui/icons-material/Dashboard';
import ScheduleIcon from '@mui/icons-material/Schedule';
import PeopleIcon from '@mui/icons-material/People';
import { Toaster } from 'react-hot-toast';
import { motion } from 'framer-motion';

import SmartScheduler from './components/MeetingScheduler';
import MeetingList from './components/MeetingList';
import Login from './components/Login';
import Dashboard from './components/Dashboard';
import Copilot from './components/Copilot';

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [mode, setMode] = useState('light');

  const colorMode = useMemo(
    () => ({
      toggleColorMode: () => {
        setMode((prevMode) => (prevMode === 'light' ? 'dark' : 'light'));
      },
    }),
    [],
  );

  const theme = useMemo(
    () =>
      createTheme({
        palette: {
          mode,
          ...(mode === 'light'
            ? {
                primary: { main: '#1976d2' },
                background: { default: '#f4f6f8', paper: '#ffffff' },
              }
            : {
                primary: { main: '#90caf9' },
                background: { default: '#121212', paper: '#1e1e1e' },
              }),
        },
        typography: {
          fontFamily: 'Inter, sans-serif',
        },
        components: {
          MuiAppBar: {
            styleOverrides: {
              root: {
                backgroundColor: mode === 'light' ? '#1976d2' : '#1e1e1e',
              }
            }
          }
        }
      }),
    [mode],
  );

  const handleLogin = () => {
    // TODO: Implement Google OAuth login
    setIsAuthenticated(true);
  };

  const handleLogout = () => {
    setIsAuthenticated(false);
  };

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Toaster position="bottom-right" reverseOrder={false} />
      <Router>
        <Box sx={{ display: 'flex' }}>
          <AppBar position="fixed" sx={{ zIndex: (theme) => theme.zIndex.drawer + 1 }}>
            <Toolbar>
              <Typography variant="h6" noWrap component="div" sx={{ flexGrow: 1 }}>
                Reclaim.ai
              </Typography>
              <IconButton sx={{ ml: 1 }} onClick={colorMode.toggleColorMode} color="inherit">
                {theme.palette.mode === 'dark' ? <Brightness7Icon /> : <Brightness4Icon />}
              </IconButton>
              {isAuthenticated ? (
                <Button color="inherit" onClick={handleLogout}>
                  Logout
                </Button>
              ) : (
                <Button color="inherit" onClick={handleLogin}>
                  Login
                </Button>
              )}
            </Toolbar>
          </AppBar>
          
          {isAuthenticated && (
            <Box component="nav" sx={{ width: 240, flexShrink: 0, mt: '64px' }}>
              <List>
                <ListItem disablePadding component={RouterLink} to="/">
                  <ListItemButton>
                    <ListItemIcon><DashboardIcon /></ListItemIcon>
                    <ListItemText primary="Copilot" />
                  </ListItemButton>
                </ListItem>
                <ListItem disablePadding component={RouterLink} to="/dashboard">
                  <ListItemButton>
                    <ListItemIcon><DashboardIcon /></ListItemIcon>
                    <ListItemText primary="Dashboard" />
                  </ListItemButton>
                </ListItem>
                <ListItem disablePadding component={RouterLink} to="/schedule">
                  <ListItemButton>
                    <ListItemIcon><ScheduleIcon /></ListItemIcon>
                    <ListItemText primary="Smart Scheduler" />
                  </ListItemButton>
                </ListItem>
                <ListItem disablePadding component={RouterLink} to="/meetings">
                  <ListItemButton>
                    <ListItemIcon><PeopleIcon /></ListItemIcon>
                    <ListItemText primary="Meeting List" />
                  </ListItemButton>
                </ListItem>
              </List>
            </Box>
          )}

          <Box component="main" sx={{ flexGrow: 1, p: 3, mt: '64px' }}>
            {isAuthenticated ? (
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -20 }}
                transition={{ duration: 0.3 }}
              >
                <Routes>
                  <Route path="/" element={
                    <CssVarsProvider>
                      <Copilot />
                    </CssVarsProvider>
                  } />
                  <Route path="/dashboard" element={<Dashboard />} />
                  <Route path="/schedule" element={<SmartScheduler />} />
                  <Route path="/meetings" element={<MeetingList />} />
                </Routes>
              </motion.div>
            ) : (
              <Login onLogin={handleLogin} />
            )}
          </Box>
        </Box>
      </Router>
    </ThemeProvider>
  );
}

export default App; 