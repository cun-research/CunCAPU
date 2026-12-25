/* CunCAPU as a C library: libcuncapu.so, cuncapu.dll. Texts are UTF-8 and end with a zero byte. */
#ifndef CUNCAPU_H
#define CUNCAPU_H
#include <stddef.h>
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
typedef struct cuncapu cuncapu; /* one thread at a time */

/* An .onnx file with vocab.json beside it, or their folder. NULL: no such model. */
cuncapu *cuncapu_load(const char *path);
/* The same with the contents of the .onnx file and of vocab.json. */
cuncapu *cuncapu_from_bytes(const uint8_t *onnx, size_t onnx_len, const uint8_t *vocab, size_t vocab_len);
/* The text with marks and capitals. mode: "restore" (also NULL), "preserve" or "stream". NULL: the text is not UTF-8. */
char *cuncapu_restore(cuncapu *model, const char *text, const char *mode);
void cuncapu_free_text(char *text);
void cuncapu_free(cuncapu *model);
#ifdef __cplusplus
}
#endif
#endif
