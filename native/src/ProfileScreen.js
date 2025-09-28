import React, { useEffect, useState } from 'react';
import { View, Text, Button, Alert } from 'react-native';
import AppleHealthKit from 'react-native-health';

const PERMS = AppleHealthKit.Constants.Permissions;

export default function ProfileScreen({ navigation }){
  const [profile, setProfile] = useState(null);
  const [todaySteps, setTodaySteps] = useState(0);

  useEffect(() => {
    const init = async () => {
      AppleHealthKit.initHealthKit({ permissions: { read: [PERMS.StepCount] } }, (err) => {
        if (err) {
          Alert.alert('HealthKit not available or permission denied');
          return;
        }
        fetchToday();
      });

      const r = await fetch(`${global.API}/api/user/profile`, { headers: { 'Authorization': 'Bearer ' + global.AUTH_TOKEN }});
      const data = await r.json();
      if(r.ok) setProfile(data);
    };
    init();
  }, []);

  const fetchToday = () => {
    const options = { date: new Date().toISOString(), includeManuallyAdded: false };
    AppleHealthKit.getStepCount(options, (err, results) => {
      if (err) { console.log('getStepCount error', err); return; }
      setTodaySteps(results.value || 0);
    });
  };

  const syncSteps = async () => {
    const r = await fetch(`${global.API}/api/steps/sync`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Authorization': 'Bearer ' + global.AUTH_TOKEN },
      body: JSON.stringify({ steps_count: Math.round(todaySteps) })
    });
    const data = await r.json();
    if(r.ok){ Alert.alert('Synced', `${data.steps} steps uploaded.`); }
    else { Alert.alert('Sync failed', data.error || ''); }
  };

  return (
    <View style={{ padding: 20 }}>
      <Text style={{ fontSize: 24, marginBottom: 8 }}>Profile</Text>
      {profile && (
        <>
          <Text>Username: {profile.username}</Text>
          <Text>Lifetime Steps: {profile.total_steps_life}</Text>
          {profile.current_journey && (
            <Text>Journey: {profile.current_journey.start_city} → {profile.current_journey.end_city} ({profile.current_journey.progress_pct.toFixed(1)}%)</Text>
          )}
          <Text style={{ marginTop: 16 }}>Today's steps (HealthKit): {Math.round(todaySteps)}</Text>
          <Button title="Sync Steps to Backend" onPress={syncSteps} />
        </>
      )}
      <View style={{ height: 12 }} />
      <Button title="Settings" onPress={() => navigation.navigate('Settings')} />
    </View>
  );
}
