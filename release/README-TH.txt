X Invader — มอดภาษาไทย 1.1.0
================================

ติดตั้ง (ไม่ต้องรันโปรแกรมใด ๆ)
1. หาโฟลเดอร์เกม: Steam > คลิกขวาที่เกม > Manage > Browse local files
   (โฟลเดอร์ที่มีไฟล์ "X Invader.exe")
2. แตก zip แล้วคัดลอกทุกอย่างข้างในไปวางในโฟลเดอร์นั้น จะได้:
     X Invader.exe            (ของเกม)
     winhttp.dll              (ของมอด)
     doorstop_config.ini      (ของมอด)
     XInvaderThai\            (ของมอด)
3. เข้าเกม > Settings > LANGUAGE กดลูกศรจนเป็น "ภาษาไทย"

ถอนการติดตั้ง
- ลบ winhttp.dll, doorstop_config.ini และโฟลเดอร์ XInvaderThai ออกจากโฟลเดอร์เกม
- ไฟล์ของเกมไม่ถูกแก้ไขเลย เกมอัปเดตแล้วมอดยังอยู่ (ถ้าเกมเปลี่ยนโค้ดมาก มอดจะปิดตัวเองและเกมเล่นเป็นภาษาเดิม)

มอดทำงานอย่างไร
- winhttp.dll คือ Unity Doorstop 4.4.0 (โอเพนซอร์ส, LGPL 2.1) โหลด XInvaderThai\XInvaderThai.Loader.dll ตอนเปิดเกม
- ตัวโหลดอ่าน Assembly-CSharp.dll ของเกม เพิ่มการเรียก 4 จุด (โหลดมอด, เลือกคอลัมน์ภาษา, รหัสภาษาบทสนทนา)
  ในหน่วยความจำเท่านั้น ไม่เขียนไฟล์เกม ไม่ต่อเน็ต ไม่แตะ registry ไม่ต้องใช้สิทธิ์แอดมิน
- บันทึกการทำงานอยู่ที่ XInvaderThai\loader.log และ XInvaderThai\XInvaderThai.log
- รายชื่อไฟล์ทุกไฟล์พร้อม SHA-256 อยู่ใน XInvaderThai\FILES.txt

ถ้าเคยติดตั้งเวอร์ชัน 1.0.0 (ที่ใช้ XInvaderThaiSetup.exe)
- ใน Steam ใช้ Verify integrity of game files ก่อน แล้วลบโฟลเดอร์ XInvaderThai เก่า จากนั้นติดตั้งตามข้างบน

ปรับขนาดตัวอักษรไทย: แก้ FontScale ใน XInvaderThai\config.ini (0.5 - 1.5)

หมายเหตุ
- มอดนี้ไม่มีข้อความภาษาอังกฤษของเกมอยู่ข้างใน บรรทัดที่ไม่มีคำแปลจะแสดงข้อความจากเกมของคุณเอง
- แปลโดยใช้ AI (Claude) ช่วย
- ฟอนต์ไทยดัดแปลงจาก Kanit (SIL Open Font License 1.1 ดู OFL.txt)
