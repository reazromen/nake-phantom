#include <Arduino.h>
#include <WiFi.h>
#include <HTTPClient.h>
#include <Preferences.h>
#include <esp_mac.h>
Preferences prefs;
String ssid, pass, gateway, token, input, deviceId;
uint32_t lastAttempt=0,lastBeat=0;
bool configured=false, wasConnected=false;
void loadConfig() {
  prefs.begin("phantom",true);
  ssid=prefs.getString("ssid",""); pass=prefs.getString("pass","");
  gateway=prefs.getString("gateway",""); token=prefs.getString("token","");
  prefs.end();
  configured=ssid.length()>0 && gateway.startsWith("http://") && token.length()>=32;
}
void connectNetwork(){
  if(!configured) return;
  WiFi.mode(WIFI_STA); WiFi.setHostname(deviceId.c_str());
  WiFi.setAutoReconnect(true); WiFi.begin(ssid.c_str(),pass.c_str());
  lastAttempt=millis();
}
void provision(String line){
  if(line=="STATUS"){
    Serial.printf("configured=%d connected=%d ip=%s\n",configured,WiFi.isConnected(),WiFi.localIP().toString().c_str());
    return;
  }
  if(line=="RESET"){
    prefs.begin("phantom",false); prefs.clear(); prefs.end();
    WiFi.disconnect(true,true); loadConfig(); Serial.println("Configuration cleared"); return;
  }
  if(!line.startsWith("SET\t")){Serial.println("Use SET with four tab-separated fields or STATUS");return;}
  int a=line.indexOf('\t',4), b=a<0?-1:line.indexOf('\t',a+1), c=b<0?-1:line.indexOf('\t',b+1);
  if(a<0||b<0||c<0){Serial.println("Invalid configuration");return;}
  String s=line.substring(4,a),p=line.substring(a+1,b),g=line.substring(b+1,c),t=line.substring(c+1);
  if(!s.length()||s.length()>32||p.length()>63||!g.startsWith("http://")||g.length()>100||t.length()<32||t.length()>128){Serial.println("Invalid configuration");return;}
  prefs.begin("phantom",false);prefs.putString("ssid",s);prefs.putString("pass",p);prefs.putString("gateway",g);prefs.putString("token",t);prefs.end();
  WiFi.disconnect();loadConfig();connectNetwork();Serial.println("Configuration saved; connecting");
}
void setup(){
  Serial.begin(115200);
  uint8_t mac[6];esp_read_mac(mac,ESP_MAC_WIFI_STA);
  char id[32];snprintf(id,sizeof(id),"phantom-%02x%02x%02x",mac[3],mac[4],mac[5]);deviceId=id;
  WiFi.persistent(false);loadConfig();
  Serial.println("NAKE PHANTOM headless 0.1.0; motor and LED output disabled");
  if(configured)connectNetwork();else Serial.println("Awaiting local serial provisioning");
}
void loop(){
  while(Serial.available()){
    char ch=Serial.read();
    if(ch=='\r')continue;
    if(ch=='\n'){provision(input);input="";}
    else if(input.length()<512)input+=ch;
    else input="";
  }
  if(configured){
    bool connected=WiFi.isConnected();
    if(connected&&!wasConnected)Serial.printf("WiFi connected: %s\n",WiFi.localIP().toString().c_str());
    wasConnected=connected;
    if(!connected&&millis()-lastAttempt>20000)connectNetwork();
    if(connected&&millis()-lastBeat>=5000){
      lastBeat=millis();
      HTTPClient http;
      http.setTimeout(2500);http.setConnectTimeout(2000);
      if(http.begin(gateway+"/api/device/heartbeat")){
        http.addHeader("Authorization","Bearer "+token);
        http.addHeader("Content-Type","application/json");
        String body="{\"id\":\""+deviceId+"\",\"firmware\":\"0.1.0-headless\",\"rssi\":"+String(WiFi.RSSI())+",\"uptime_s\":"+String(millis()/1000)+"}";
        int status=http.POST(body);http.end();
        Serial.printf("Gateway heartbeat: %d\n",status);
      }
    }
  }
  delay(20);
}
