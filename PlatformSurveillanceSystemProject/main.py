import sys
import time
import schedule
import os
import socket
import psutil
import smtplib
from email.message import EmailMessage


def CreateLog(FolderName):
    Border = "-"*50
    ret = False
    ret = os.path.exists(FolderName)
    if (ret == True):
      ret = os.path.isdir(FolderName)
      if(ret == False):
          print("Unable to Create the folder")
          return
      
    else:
        os.mkdir(FolderName)
        print("Folder Created successfully")

    timestamp = time.strftime("%Y-%m-%d_%H-%M-%S")
    FileName = os.path.join(FolderName,"Marvellous_%s.log" %timestamp)
    print("File Gets Created with Name",FileName)

    fobj = open(FileName,"w")
    fobj.write(Border+"\n")

    #Header Start
    fobj.write("---- Marvellous Platform Surveillance System -----\n")
    fobj.write("Log created at : "+time.ctime()+"\n")
    fobj.write("System Name:"+socket.gethostname()+"\n")


    try:
      count = 0

      for _ in psutil.process_iter():
         count = count + 1
      ProcessRunning = (str(len(psutil.pids())))
      fobj.write("Total Running Process:"+str(ProcessRunning)+"\n")

      fobj.write(Border+"\n\n")
    
    except psutil.AccessDenied:
      fobj.write("Access Denied while reading process info\n")
      #Header End 

    Data = ProcesssMonitoring()
    summary = GenerateSummary(Data)  
    fobj.write(summary)              


    for info in Data:
          fobj.write("PID : %s\n" %info.get("pid"))
          fobj.write("Name : %s\n" %info.get("name"))
          fobj.write("Username : %s\n" %info.get("username"))
          fobj.write("Status : %s\n" %info.get("status"))
          fobj.write("Start time : %s\n" %info.get("create_time"))
          fobj.write("CPU %% : %.2f\n" %info.get("cpu_percent"))
          fobj.write("Memory(RSS): %.2f MB\n" %info.get("memory_(RSS)"))
          fobj.write("Total thread : %s\n" %info.get("total_thread"))
          fobj.write("Open Files Count %s\n" %info.get("open_Files_Count"))
          fobj.write(Border+"\n")

    top_memory_processes(fobj, n=10)

    return FileName, summary  
     
  
def ProcesssMonitoring():
      Data = []

      for pros in psutil.process_iter():
        try:
           pros.cpu_percent()
        except:
           pass
      
      time.sleep(1)

      for pros in psutil.process_iter():
        try:
            info = pros.as_dict(attrs=["pid","name","username","status","create_time"])

            try:
               info["create_time"] = time.strftime("%Y-%m-%d_%H-%M-%S",time.localtime(info["create_time"]))

            except:
               info["create_time"] = "NA"

            info["cpu_percent"] = pros.cpu_percent(None)      
            info["memory_(RSS)"] = pros.memory_info().rss / (1024*1024)
            info["total_thread"] = pros.num_threads()
            try:
              info["open_Files_Count"] = len(pros.open_files())
            except:
              info["open_Files_Count"] = 0
            
            Data.append(info)
        
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
           pass
        

      return Data
         

def top_memory_processes(fobj, n=10):
    
    process_list = []

    for proc in psutil.process_iter(['pid', 'name', 'memory_info', 'memory_percent']):
        try:
            info = proc.info
            process_list.append({
                "name": info['name'],
                "pid": info['pid'],
                "rss": info['memory_info'].rss / (1024 * 1024),  # Convert bytes to MB
                "mem_percent": info['memory_percent']
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue

    # Sort by memory percent descending
    top_processes = sorted(process_list, key=lambda x: x['mem_percent'], reverse=True)[:n]

    # Write directly to log file
    fobj.write("\n" + "-"*70 + "\n")
    fobj.write(f"---------------------- Top {n} Memory Consuming Processes ----------------------\n\n")

    for i, proc in enumerate(top_processes, start=1):
        fobj.write(f"{i}. {proc['name']:<15} | PID: {proc['pid']:<5} | RSS: {proc['rss']:.0f} MB | Memory %: {proc['mem_percent']:.2f}\n")

    fobj.write("-"*70 + "\n")


def GenerateSummary(Data):

    total_processes = len(Data)

    top_cpu = max(Data, key=lambda x: x["cpu_percent"])
    top_memory = max(Data, key=lambda x: x["memory_(RSS)"])
    top_thread = max(Data, key=lambda x: x["total_thread"])
    top_open_files = max(Data, key=lambda x: x["open_Files_Count"])

    summary_text = f"""
        ================ SUMMARY REPORT ================

        Total Running Processes : {total_processes}

        Top CPU Usage Process :
        Name : {top_cpu['name']}
        PID  : {top_cpu['pid']}
        CPU  : {top_cpu['cpu_percent']:.2f} %

        Top Memory Usage Process :
        Name : {top_memory['name']}
        PID  : {top_memory['pid']}
        RSS  : {top_memory['memory_(RSS)']:.2f} MB

        Top Thread Count Process :
        Name : {top_thread['name']}
        Threads : {top_thread['total_thread']}

        Top Open File Process :
        Name : {top_open_files['name']}
        Open Files : {top_open_files['open_Files_Count']}

        ================================================
        """

    return summary_text


def SendEmail(receiver_email, summary_text, log_file_path):

    sender_email = "classmar047@gmail.com"
    sender_password = ""

    msg = EmailMessage()
    msg["Subject"] = "Platform Surveillance System Report"
    msg["From"] = sender_email
    msg["To"] = receiver_email

    # This is the summary in body
    msg.set_content(summary_text)
    

    # Attach log file
    with open(log_file_path, "rb") as f:
        file_data = f.read()

    msg.add_attachment(file_data,
                       maintype="application",
                       subtype="octet-stream",
                       filename=os.path.basename(log_file_path))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(sender_email, sender_password)
        smtp.send_message(msg)


def main():
    
    if (len(sys.argv) == 2): 
        #nested if else
        if (sys.argv[1] == "--h" or sys.argv[1] == "--H"):
          if (sys.argv[1] == "--h" or sys.argv[1] == "--H"):

            print("\n================ Platform Surveillance System ================\n")

            print("This automation script monitors system processes and generates")
            print("detailed log reports with periodic email notifications.\n")

            print("Features Included:\n")

            print("1. Thread Monitoring Feature")
            print("   - Displays Process Name")
            print("   - PID")
            print("   - Number of Threads created by each process\n")

            print("2. Open Files Monitoring Feature")
            print("   - Displays number of files opened by each process")
            print("   - Handles permission errors")
            print("   - Logs 'Access Denied' when required\n")

            print("3. Actual Memory Allocation Feature")
            print("   - RSS (Resident Set Size)")
            print("   - VMS (Virtual Memory Size)")
            print("   - Memory Percentage")
            print("   - Top 10 Memory Consuming Processes\n")

            print("4. Periodic Email Reporting Feature")
            print("   - Sends system report automatically at regular intervals")
            print("   - Email contains log file attachment")
            print("   - Email contains system summary including:")
            print("       * Total Processes")
            print("       * Top CPU Usage Process")
            print("       * Top Memory Usage Process")
            print("       * Top Thread Count Process")
            print("       * Top Open File Process\n")

            print("All outputs are stored in log file with timestamp.")
            print("No console output is used as per automation rules.\n")

            print("==============================================================\n")

      
        elif sys.argv[1] == "--u" or sys.argv[1] == "--U":
            print("\n================ Usage Instructions ================\n")

            print("Usage:")
            print("PlatformSurveillance.py TimeInterval LogFolder ReceiverEmail \n")

            print("Example:")
            print("PlatformSurveillance.py 1 Marvellous receiver@gmail.com \n")

            print("Where:")
            print("   1                     -> Time interval in minutes\n")
            print("   Marvellous            -> Folder where log files will be created")
            print("   receiver@gmail.com    -> Email address to receive reports\n")
            
            print("The system will:")
            print("   - Create log file inside specified folder")
            print("   - Monitor CPU, Memory, Threads, Open Files")
            print("   - Generate summary report")
            print("   - Send periodic email with log attachment\n")

            print("====================================================\n")
        
        else:
          print("Unable to proceed as there is no such option")
          print("Use --h or --H for help.")
          print("Use --u or --U for usage.")
       

    elif (len(sys.argv) == 4):
        print("Inside projects logic")

        interval = int(sys.argv[1])
        log_folder = sys.argv[2]
        receiver_email = sys.argv[3]

        print("Time interval :", interval)
        print("Directory name :", log_folder)
        print("Receiver mail :", receiver_email)

        def Job():
          try:
              log_file, summary = CreateLog(log_folder)
              SendEmail(receiver_email, summary, log_file)
              print("Mail sent successfully")
          except Exception as e:
              print("Error:", e)

        schedule.every(1).minutes.do(Job)
  
        print("Platform Surveillance System started successfully")
        print("Press Ctrl + C to stop execution")
          
        try:
            while True:
              schedule.run_pending()
              time.sleep(1)
        except KeyboardInterrupt:
              print("Stopped by user")
      
    else:
        print("Invalid Command Arguments")
        print("To get more Information Please enter Following Commands")
        print("--h or --H to see What Actually program Does")
        print("--u or --U to see Usage")    

         
if __name__=="__main__":
  main()