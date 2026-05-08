import React, { useState } from 'react';
import {
  Box,
  TextField,
  Button,
  Typography,
  Paper,
  Alert,
  CircularProgress,
  FormControlLabel,
  Switch
} from '@mui/material';
import axios from 'axios';

interface FeedbackFormProps {
  mode: 'peer' | 'feedback-for-other';
  onFeedbackGenerated: (result: any) => void;
}

const FeedbackForm: React.FC<FeedbackFormProps> = ({ mode, onFeedbackGenerated }) => {
  const [text, setText] = useState('');
  const [personName, setPersonName] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [sendNotification, setSendNotification] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!text.trim()) {
      setError('Please enter some text to analyze');
      return;
    }

    if (mode === 'feedback-for-other' && !personName.trim()) {
      setError('Please enter the person\'s name');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const payload: any = { text };
      if (mode === 'feedback-for-other') {
        payload.person_name = personName;
      }

      const response = await axios.post('/api/feedback/packet', payload, {
        headers: {
          'X-API-Key': process.env.REACT_APP_API_KEY || 'dev-key'
        }
      });

      // Send notification if enabled
      if (sendNotification) {
        try {
          await axios.post('/api/notify', {
            message: JSON.stringify(response.data.packet),
            title: `Feedback Generated - ${personName || 'Peer'}`,
            notification_type: 'feedback'
          }, {
            headers: {
              'X-API-Key': process.env.REACT_APP_API_KEY || 'dev-key'
            }
          });
        } catch (notifyErr) {
          console.warn('Failed to send notification:', notifyErr);
          // Don't fail the whole operation if notification fails
        }
      }

      onFeedbackGenerated(response.data);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to generate feedback packet');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Paper elevation={2} sx={{ p: 3, mb: 4 }}>
      <Typography variant="h6" gutterBottom>
        {mode === 'peer' ? 'Generate Peer Feedback Packet' : 'Generate Feedback for Someone Else'}
      </Typography>

      <Typography variant="body2" color="text.secondary" paragraph>
        {mode === 'peer'
          ? 'Enter raw text (chats, emails, notes) to generate an anonymous peer feedback packet.'
          : 'Enter raw text about another person to generate structured feedback.'
        }
      </Typography>

      <Box component="form" onSubmit={handleSubmit} sx={{ mt: 2 }}>
        {mode === 'feedback-for-other' && (
          <TextField
            fullWidth
            label="Person Name"
            value={personName}
            onChange={(e) => setPersonName(e.target.value)}
            margin="normal"
            required
            placeholder="Enter the name of the person"
          />
        )}

        <TextField
          fullWidth
          label="Raw Text"
          multiline
          rows={6}
          value={text}
          onChange={(e) => setText(e.target.value)}
          margin="normal"
          required
          placeholder="Paste the raw text here (emails, chat logs, notes, etc.)"
        />

        {error && (
          <Alert severity="error" sx={{ mt: 2 }}>
            {error}
          </Alert>
        )}

        <Box sx={{ mt: 2, display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <FormControlLabel
            control={
              <Switch
                checked={sendNotification}
                onChange={(e) => setSendNotification(e.target.checked)}
                color="primary"
              />
            }
            label="Send notification to Slack/Teams"
          />
        </Box>

        <Box sx={{ mt: 3, display: 'flex', justifyContent: 'flex-end' }}>
          <Button
            type="submit"
            variant="contained"
            disabled={loading}
            startIcon={loading ? <CircularProgress size={20} /> : null}
          >
            {loading ? 'Generating...' : 'Generate Feedback Packet'}
          </Button>
        </Box>
      </Box>
    </Paper>
  );
};

export default FeedbackForm;