import React, { useState } from 'react';
import { View, Text, TextInput, Button, Alert } from 'react-native';

const API = 'http://localhost:5000'; // replace with your backend host/IP as needed

export default function LoginScreen({ navigation }){
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');

  const register = async () => {
    const r = await fetch(`${API}/api/register`, {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({username, password})});
    if(r.ok){ Alert.alert('Registered. Now login.'); } else { Alert.alert('Registration failed'); }
  };

  const login = async () => {
    const r = await fetch(`${API}/api/login`, {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({username, password})});
    const data = await r.json();
    if(r.ok){
      global.AUTH_TOKEN = data.token;
      global.API = API;
      navigation.replace('Profile');
    } else {
      Alert.alert('Login failed');
    }
  };

  return (
    <View style={{ padding:20 }}>
      <Text style={{ fontSize:24, marginBottom:16 }}>StepUp Login</Text>
      <TextInput placeholder="Username" value={username} onChangeText={setUsername} style={{ borderWidth:1, marginBottom:10, padding:8 }} />
      <TextInput placeholder="Password" value={password} onChangeText={setPassword} secureTextEntry style={{ borderWidth:1, marginBottom:10, padding:8 }} />
      <Button title="Register" onPress={register} />
      <View style={{ height:10 }} />
      <Button title="Login" onPress={login} />
    </View>
  );
}
