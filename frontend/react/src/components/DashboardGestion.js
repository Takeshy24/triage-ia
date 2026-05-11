import {
  Box,
  Card,
  CardContent,
  Divider,
  Grid,
  Typography,
} from '@mui/material';

import Charts from './Charts';
import MetricCard from './MetricCard';
import React from 'react';

function DashboardGestion() {
  const kpis = [
    { value: '1,247', label: 'Total Triajes', delta: '+12.5%', color: '#667eea' },
    { value: '94.3%', label: 'Sincronización HCE', delta: '+2.1%', color: '#2ECC40' },
    { value: '87.5%', label: 'Cumplimiento Tiempo', delta: '-1.2%', color: '#FF851B', negative: true },
    { value: '4.2/5', label: 'Satisfacción', delta: '+0.3', color: '#0074D9' },
  ];

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        📈 Dashboard de Gestión
      </Typography>
      <Typography variant="body2" color="text.secondary" gutterBottom>
        Métricas agregadas y tendencias del sistema
      </Typography>

      <Grid container spacing={3} sx={{ mt: 2 }}>
        {kpis.map((kpi, index) => (
          <Grid item xs={12} sm={6} md={3} key={index}>
            <MetricCard {...kpi} icon={null} />
          </Grid>
        ))}
      </Grid>

      <Grid container spacing={3} sx={{ mt: 2 }}>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Evolución Semanal de Triajes
              </Typography>
              <Charts.AreaChart dataType="weekly" />
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Productividad por Profesional
              </Typography>
              <Charts.BarChart />
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      <Card sx={{ mt: 3 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            Indicadores de Calidad
          </Typography>
          <Charts.RadarChart />
        </CardContent>
      </Card>
    </Box>
  );
}

export default DashboardGestion;