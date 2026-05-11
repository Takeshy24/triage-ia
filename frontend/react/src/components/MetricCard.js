import { Avatar, Box, Card, CardContent, Typography } from '@mui/material';

import React from 'react';

function MetricCard({ icon, value, label, delta, color, negative }) {
  return (
    <Card>
      <CardContent>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start' }}>
          <Box>
            <Typography variant="body2" color="text.secondary" gutterBottom>
              {label}
            </Typography>
            <Typography variant="h4" component="div" sx={{ fontWeight: 'bold', color: color || 'text.primary' }}>
              {value}
            </Typography>
            {delta && (
              <Typography
                variant="body2"
                sx={{
                  color: negative ? 'error.main' : 'success.main',
                  fontWeight: 500,
                  mt: 0.5,
                }}
              >
                {delta} vs período anterior
              </Typography>
            )}
          </Box>
          {icon && (
            <Avatar
              sx={{
                bgcolor: `${color}15`,
                width: 56,
                height: 56,
              }}
            >
              {icon}
            </Avatar>
          )}
        </Box>
      </CardContent>
    </Card>
  );
}

export default MetricCard;