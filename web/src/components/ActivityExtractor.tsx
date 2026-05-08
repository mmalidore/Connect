import React, { useState } from 'react';
import {
  Box,
  TextField,
  Button,
  Typography,
  Paper,
  Alert,
  CircularProgress,
  FormControl,
  InputLabel,
  Select,
  MenuItem
} from '@mui/material';
import axios from 'axios';

interface ActivityExtractorProps {
  onActivityExtracted: (result: any) => void;
}

const ActivityExtractor: React.FC<ActivityExtractorProps> = ({ onActivityExtracted }) => {
  const [text, setText] = useState('');
  const [source, setSource] = useState('Other');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!text.trim()) {
      setError('Please enter some text to analyze');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await axios.post('/api/activity/extract', {
        text,
        source
      }, {
        headers: {
          'X-API-Key': process.env.REACT_APP_API_KEY || 'dev-key'
        }
      });

      onActivityExtracted(response.data);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to extract activities');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Paper elevation={2} sx={{ p: 3, mb: 4 }}>
      <Typography variant="h6" gutterBottom>
        Extract Structured Activities
      </Typography>

      <Typography variant="body2" color="text.secondary" paragraph>
        Enter raw text from various sources to extract and structure activities, feedback moments, and other relevant information.
      </Typography>

      <Box component="form" onSubmit={handleSubmit} sx={{ mt: 2 }}>
        <FormControl fullWidth margin="normal">
          <InputLabel>Source Type</InputLabel>
          <Select
            value={source}
            label="Source Type"
            onChange={(e) => setSource(e.target.value)}
          >
            <MenuItem value="Teams Chat">Teams Chat</MenuItem>
            <MenuItem value="Email">Email</MenuItem>
            <MenuItem value="ICM">ICM</MenuItem>
            <MenuItem value="Work Item">Work Item</MenuItem>
            <MenuItem value="Other">Other</MenuItem>
          </Select>
        </FormControl>

        <TextField
          fullWidth
          label="Raw Text"
          multiline
          rows={8}
          value={text}
          onChange={(e) => setText(e.target.value)}
          margin="normal"
          required
          placeholder="Paste the raw text here (conversations, emails, work items, etc.)"
        />

        {error && (
          <Alert severity="error" sx={{ mt: 2 }}>
            {error}
          </Alert>
        )}

        <Box sx={{ mt: 3, display: 'flex', justifyContent: 'flex-end' }}>
          <Button
            type="submit"
            variant="contained"
            disabled={loading}
            startIcon={loading ? <CircularProgress size={20} /> : null}
          >
            {loading ? 'Extracting...' : 'Extract Activities'}
          </Button>
        </Box>
      </Box>
    </Paper>
  );
};

export default ActivityExtractor;