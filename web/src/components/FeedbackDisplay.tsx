import React from 'react';
import {
  Box,
  Typography,
  Paper,
  Divider,
  Chip
} from '@mui/material';

interface FeedbackDisplayProps {
  result: any;
  mode: 'peer' | 'feedback-for-other';
}

const FeedbackDisplay: React.FC<FeedbackDisplayProps> = ({ result, mode }) => {
  if (!result || !result.packet) {
    return null;
  }

  const packet = result.packet;

  return (
    <Paper elevation={2} sx={{ p: 3, mt: 4 }}>
      <Typography variant="h6" gutterBottom>
        Generated Feedback Packet
      </Typography>

      <Box sx={{ mb: 2 }}>
        <Chip
          label={packet.type || mode}
          color="primary"
          variant="outlined"
        />
        {packet.person_name && (
          <Chip
            label={`For: ${packet.person_name}`}
            color="secondary"
            variant="outlined"
            sx={{ ml: 1 }}
          />
        )}
      </Box>

      <Divider sx={{ my: 2 }} />

      <Box sx={{ mb: 3 }}>
        <Typography variant="subtitle1" fontWeight="bold" color="primary">
          Strengths
        </Typography>
        <Typography variant="body1" sx={{ mt: 1, whiteSpace: 'pre-wrap' }}>
          {packet.strengths || 'No strengths identified'}
        </Typography>
      </Box>

      <Divider sx={{ my: 2 }} />

      <Box sx={{ mb: 3 }}>
        <Typography variant="subtitle1" fontWeight="bold" color="warning.main">
          Growth Areas
        </Typography>
        <Typography variant="body1" sx={{ mt: 1, whiteSpace: 'pre-wrap' }}>
          {packet.growth_areas || 'No growth areas identified'}
        </Typography>
      </Box>

      <Divider sx={{ my: 2 }} />

      <Box sx={{ mb: 3 }}>
        <Typography variant="subtitle1" fontWeight="bold" color="success.main">
          Recommended Actions
        </Typography>
        <Typography variant="body1" sx={{ mt: 1, whiteSpace: 'pre-wrap' }}>
          {packet.recommended_actions || 'No recommendations provided'}
        </Typography>
      </Box>

      {packet.anonymous_version && (
        <>
          <Divider sx={{ my: 2 }} />
          <Box sx={{ mb: 3 }}>
            <Typography variant="subtitle1" fontWeight="bold" color="text.secondary">
              Anonymous Version
            </Typography>
            <Typography variant="body2" sx={{ mt: 1, whiteSpace: 'pre-wrap', fontStyle: 'italic' }}>
              {packet.anonymous_version}
            </Typography>
          </Box>
        </>
      )}

      <Box sx={{ mt: 3, p: 2, backgroundColor: '#f5f5f5', borderRadius: 1 }}>
        <Typography variant="caption" color="text.secondary">
          Generated at: {new Date().toLocaleString()}
        </Typography>
      </Box>
    </Paper>
  );
};

export default FeedbackDisplay;