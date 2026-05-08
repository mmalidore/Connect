import React, { useState, useEffect, createContext, useContext } from 'react';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import { Button, Paper } from '@mui/material';
import { Brightness4, Brightness7 } from '@mui/icons-material';
import FeedbackForm from './components/FeedbackForm';
import FeedbackDisplay from './components/FeedbackDisplay';
import ActivityExtractor from './components/ActivityExtractor';

// Theme context
interface ThemeContextType {
  darkMode: boolean;
  toggleDarkMode: () => void;
}

const ThemeContext = createContext<ThemeContextType | undefined>(undefined);

export const useTheme = () => {
  const context = useContext(ThemeContext);
  if (!context) {
    throw new Error('useTheme must be used within a ThemeProvider');
  }
  return context;
};

// Theme provider component
const AppThemeProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [darkMode, setDarkMode] = useState(() => {
    // Check localStorage first, then system preference
    const saved = localStorage.getItem('connect-theme');
    if (saved) {
      return saved === 'dark';
    }
    return window.matchMedia('(prefers-color-scheme: dark)').matches;
  });

  useEffect(() => {
    localStorage.setItem('connect-theme', darkMode ? 'dark' : 'light');
  }, [darkMode]);

  const toggleDarkMode = () => {
    setDarkMode(!darkMode);
  };

  const theme = createTheme({
    palette: {
      mode: darkMode ? 'dark' : 'light',
      primary: {
        main: darkMode ? '#90caf9' : '#1976d2',
      },
      secondary: {
        main: darkMode ? '#f48fb1' : '#dc004e',
      },
      background: {
        default: darkMode ? '#121212' : '#ffffff',
        paper: darkMode ? '#1e1e1e' : '#ffffff',
      },
    },
    components: {
      MuiButton: {
        styleOverrides: {
          root: {
            textTransform: 'none',
          },
        },
      },
      MuiAppBar: {
        styleOverrides: {
          root: {
            backgroundColor: darkMode ? '#1e1e1e' : '#1976d2',
          },
        },
      },
    },
  });

  return (
    <ThemeContext.Provider value={{ darkMode, toggleDarkMode }}>
      <ThemeProvider theme={theme}>
        {children}
      </ThemeProvider>
    </ThemeContext.Provider>
  );
};

type TabType = 'peer' | 'feedback-for-other' | 'activity-extraction';

function App() {
  const [activeTab, setActiveTab] = useState<TabType>('peer');
  const [feedbackResult, setFeedbackResult] = useState<any>(null);
  const [activityResult, setActivityResult] = useState<any>(null);
  const { darkMode, toggleDarkMode } = useTheme();

  const handleFeedbackGenerated = (result: any) => {
    setFeedbackResult(result);
  };

  const handleActivityExtracted = (result: any) => {
    setActivityResult(result);
  };

  return (
    <AppThemeProvider>
      <CssBaseline />
      <AppBar position="static">
        <Toolbar>
          <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
            Connect Activity & Feedback Intelligence Agent
          </Typography>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <IconButton color="inherit" onClick={toggleDarkMode}>
              {darkMode ? <Brightness7 /> : <Brightness4 />}
            </IconButton>
            <FormControlLabel
              control={
                <Switch
                  checked={darkMode}
                  onChange={toggleDarkMode}
                  color="secondary"
                />
              }
              label=""
            />
          </Box>
        </Toolbar>
      </AppBar>

      <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
        <Box sx={{ mb: 4 }}>
          <Typography variant="h4" component="h1" gutterBottom>
            Internal Feedback Tools
          </Typography>
          <Typography variant="body1" color="text.secondary" paragraph>
            Generate peer feedback packets or extract structured activities from raw text.
          </Typography>
        </Box>

        {/* Tab Navigation */}
        <Box sx={{ mb: 4 }}>
          <Paper sx={{ p: 2, mb: 2 }}>
            <Box sx={{ display: 'flex', gap: 2, flexWrap: 'wrap' }}>
              <Button
                variant={activeTab === 'peer' ? 'contained' : 'outlined'}
                onClick={() => setActiveTab('peer')}
                sx={{ minWidth: 140 }}
              >
                Peer Feedback
              </Button>
              <Button
                variant={activeTab === 'feedback-for-other' ? 'contained' : 'outlined'}
                onClick={() => setActiveTab('feedback-for-other')}
                sx={{ minWidth: 140 }}
              >
                Feedback for Others
              </Button>
              <Button
                variant={activeTab === 'activity-extraction' ? 'contained' : 'outlined'}
                onClick={() => setActiveTab('activity-extraction')}
                sx={{ minWidth: 140 }}
              >
                Activity Extraction
              </Button>
            </Box>
          </Paper>
        </Box>

        {/* Content based on active tab */}
        {activeTab === 'peer' && (
          <Box>
            <FeedbackForm
              mode="peer"
              onFeedbackGenerated={handleFeedbackGenerated}
            />
            {feedbackResult && (
              <FeedbackDisplay
                result={feedbackResult}
                mode="peer"
              />
            )}
          </Box>
        )}

        {activeTab === 'feedback-for-other' && (
          <Box>
            <FeedbackForm
              mode="feedback-for-other"
              onFeedbackGenerated={handleFeedbackGenerated}
            />
            {feedbackResult && (
              <FeedbackDisplay
                result={feedbackResult}
                mode="feedback-for-other"
              />
            )}
          </Box>
        )}

        {activeTab === 'activity-extraction' && (
          <Box>
            <ActivityExtractor
              onActivityExtracted={handleActivityExtracted}
            />
            {activityResult && (
              <Box sx={{ mt: 4 }}>
                <Typography variant="h6" gutterBottom>
                  Extracted Activities
                </Typography>
                <Paper sx={{ p: 2, backgroundColor: 'background.paper' }}>
                  <pre style={{
                    margin: 0,
                    whiteSpace: 'pre-wrap',
                    wordBreak: 'break-word',
                    fontFamily: 'monospace',
                    fontSize: '0.875rem'
                  }}>
                    {JSON.stringify(activityResult, null, 2)}
                  </pre>
                </Paper>
              </Box>
            )}
          </Box>
        )}
      </Container>
    </ThemeProvider>
  );
}

export default App;