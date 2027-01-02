package tr.atanaliz.mobil;

import android.app.*;
import android.app.job.*;
import android.content.*;
import android.content.pm.PackageManager;
import android.os.Build;
import java.io.*;
import java.net.*;
import java.text.SimpleDateFormat;
import java.util.*;
import org.json.*;

public final class RiderJob extends JobService {
    private static final String CHANNEL="jokey";
    private static final int ID=415;
    private static final String[] CITIES={"ADANA","ANKARA","ANTALYA","BURSA","DIYARBAKIR","ELAZIG","ISTANBUL","IZMIR","KOCAELI","SANLIURFA"};
    private volatile Thread worker;

    static SharedPreferences prefs(Context c){
        return c.getSharedPreferences("riders",MODE_PRIVATE);
    }
    static boolean allowed(Context c){
        NotificationManager nm=c.getSystemService(NotificationManager.class);
        NotificationChannel ch=nm.getNotificationChannel(CHANNEL);
        return (Build.VERSION.SDK_INT<33 || c.checkSelfPermission("android.permission.POST_NOTIFICATIONS")==PackageManager.PERMISSION_GRANTED)
            && nm.areNotificationsEnabled() && (ch==null || ch.getImportance()!=NotificationManager.IMPORTANCE_NONE);
    }
    static boolean enabled(Context c){return prefs(c).getBoolean("alerts",false)&&allowed(c);}
    static boolean toggle(Context c,boolean on){
        JobScheduler scheduler=c.getSystemService(JobScheduler.class);
        if(on && allowed(c)){
            c.getSystemService(NotificationManager.class).createNotificationChannel(
                new NotificationChannel(CHANNEL,"Jokey değişiklikleri",NotificationManager.IMPORTANCE_DEFAULT));
            JobInfo task=new JobInfo.Builder(ID,new ComponentName(c,RiderJob.class))
                    .setRequiredNetworkType(JobInfo.NETWORK_TYPE_ANY).setPeriodic(15*60*1000L)
                    .setPersisted(true).build();
            on=scheduler.schedule(task)==JobScheduler.RESULT_SUCCESS;
        }else{
            on=false;
            scheduler.cancel(ID);
        }
        prefs(c).edit().putBoolean("alerts",on).apply();
        return on;
    }
    private static String now(String format){
        SimpleDateFormat f=new SimpleDateFormat(format,Locale.US);
        f.setTimeZone(TimeZone.getTimeZone("Europe/Istanbul"));
        return f.format(new Date());
    }
    private static String download(String suffix)throws IOException{
        return readUrl("https://ebayi.org/s/d/"+suffix);
    }
    static String official(String day,String city)throws Exception{
        String[] names={"Adana","Ankara","Antalya","Bursa","Diyarbakır","Elazığ","İstanbul","İzmir","Kocaeli","Şanlıurfa"};
        int index=Arrays.asList(CITIES).indexOf(city);
        if(index<0||!day.matches("[0-9]{8}"))throw new IOException("program");
        String y=day.substring(0,4),m=day.substring(4,6),d=day.substring(6);
        String url="https://medya-cdn.tjk.org/raporftp/TJKPDF/"+y+"/"+y+"-"+m+"-"+d+"/CSV/GunlukYarisSonuclari/"+d+"."+m+"."+y+"-"+URLEncoder.encode(names[index],"UTF-8")+"-GunlukYarisSonuclari-TR.csv";
        return new JSONObject().put("csv",readUrl(url)).toString();
    }
    private static String readUrl(String url)throws IOException{
        HttpURLConnection conn=(HttpURLConnection)new URL(url).openConnection();
        conn.setInstanceFollowRedirects(false);
        conn.setConnectTimeout(6000);
        conn.setReadTimeout(8000);
        conn.setUseCaches(false);
        try{
            if(conn.getResponseCode()!=200)throw new IOException("program");
            try(InputStream in=conn.getInputStream();ByteArrayOutputStream buf=new ByteArrayOutputStream()){
                byte[] bytes=new byte[8192];
                int n;
                while((n=in.read(bytes))!=-1){
                    if(buf.size()+n>5000000)throw new IOException("boyut");
                    buf.write(bytes,0,n);
                }
                return buf.toString("UTF-8");
            }
        }finally{conn.disconnect();}
    }
    static String results(String day,String city)throws IOException{
        if(!day.equals(now("yyyyMMdd"))||!Arrays.asList(CITIES).contains(city))throw new IOException("tarih");
        return download("sonuclar/"+day+"/full/"+city+".json");
    }
    static synchronized JSONObject program(Context c,String day,String city)throws Exception{
        if(!day.equals(now("yyyyMMdd"))||!Arrays.asList(CITIES).contains(city))throw new IOException("tarih");
        JSONObject raw=new JSONObject(download("program/"+day+"/full/"+city+".json"));
        JSONArray races=raw.getJSONArray("kosular");
        SharedPreferences store=prefs(c);
        String prefix="day."+day+".";
        SharedPreferences.Editor edit=store.edit();
        for(String k:store.getAll().keySet())if(k.startsWith("day.")&&!k.startsWith(prefix))edit.remove(k);
        for(int i=0;i<races.length();i++){
            JSONObject r=races.getJSONObject(i);
            if(!now("dd/MM/yyyy").equals(r.getString("TARIH")))throw new IOException("yanlış gün");
            JSONArray horses=r.getJSONArray("atlar");
            for(int j=0;j<horses.length();j++){
                JSONObject a=horses.getJSONObject(j);
                if(a.optBoolean("KOSMAZ")||a.optLong("KOD")<=0||a.optLong("JOKEYKODU")<=0||a.isNull("JOKEYADI"))continue;
                String name=a.getString("JOKEYADI").trim();
                if(name.isEmpty())continue;
                String key=prefix+city+"."+r.getString("NO")+"."+a.getLong("KOD");
                String prev=store.getString(key+".name","");
                long rider=a.getLong("JOKEYKODU"),old=store.getLong(key,0);
                String changed=store.getString(key+".old","");
                if(old>0 && old!=rider && r.getString("SAAT").compareTo(now("HH:mm"))>0){
                    changed=prev;
                    edit.putString(key+".old",prev);
                    if(enabled(c)){
                        Intent target=new Intent(c,MainActivity.class);
                        PendingIntent open=PendingIntent.getActivity(c,0,target,PendingIntent.FLAG_IMMUTABLE);
                        String title=city+" "+r.getString("NO")+". koşu · "+a.getString("AD");
                        String message=prev+" → "+name;
                        Notification n=new Notification.Builder(c,CHANNEL)
                            .setSmallIcon(android.R.drawable.ic_dialog_info)
                            .setContentTitle(title).setContentText(message)
                            .setStyle(new Notification.BigTextStyle().bigText(message))
                            .setContentIntent(open).setAutoCancel(true).build();
                        try{c.getSystemService(NotificationManager.class).notify(key.hashCode(),n);}
                        catch(SecurityException ignored){}
                    }
                }
                if(!changed.isEmpty())a.put("ONCEKI_PROGRAM_JOKEY",changed);
                edit.putLong(key,rider).putString(key+".name",name);
            }
        }
        edit.apply();
        raw.put("checked",now("HH:mm"));
        return raw;
    }
    @Override public boolean onStartJob(final JobParameters params){
        if(!enabled(this))return false;
        worker=new Thread(new Runnable(){
            public void run(){
                boolean retry=false;
                try{
                    String day=now("yyyyMMdd");
                    JSONArray cities=new JSONArray(download("program/"+day+"/yarislar.json"));
                    for(int i=0;i<cities.length()&&!Thread.currentThread().isInterrupted();i++){
                        String city=cities.getJSONObject(i).getString("KEY");
                        if(!Arrays.asList(CITIES).contains(city))continue;
                        try{program(RiderJob.this,day,city);}catch(Exception ex){retry=true;}
                    }
                }catch(Exception ex){retry=true;}
                if(!Thread.currentThread().isInterrupted())jobFinished(params,retry);
            }
        });
        worker.start();
        return true;
    }
    @Override public boolean onStopJob(JobParameters params){
        if(worker!=null)worker.interrupt();
        return true;
    }
}
