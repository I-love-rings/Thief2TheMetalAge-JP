int jp_load(const WCHAR *path);
int call_draw(void *font,const unsigned char *s,int x,int y);
int jp_hook(unsigned char *image); /* 1=成功 */
extern void *o_width,*o_wh,*o_draw,*o_wrap;
