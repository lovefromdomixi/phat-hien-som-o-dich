// Kho khóa CHỈ DÙNG KHI CHẠY TEST trên Linux (Windows dùng kho chứng chỉ có sẵn).
// Khóa cột "đã mã hóa" ở đây chỉ là khóa XOR 0x5A, không có giá trị bảo mật.
#include <sql.h>
#include <sqlext.h>
#include <string.h>
#include <stdlib.h>
#include "msodbcsql.h"
static int Giai(CEKEYSTORECONTEXT*c,errFunc*e,const wchar_t*p,const wchar_t*a,unsigned char*in,unsigned short n,unsigned char**out,unsigned short*m){
  unsigned char*o=malloc(n);if(!o)return 0;for(int i=0;i<n;i++)o[i]=in[i]^0x5A;*out=o;*m=n;return 1;}
static CEKEYSTOREPROVIDER P={L"KHOA_THU",0,0,0,Giai,0};
CEKEYSTOREPROVIDER*CEKeystoreProvider[]={&P,0};
