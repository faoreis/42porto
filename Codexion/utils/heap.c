#include "codexion.h"

int			heap_init(t_heap *h, int capacity);
void		heap_free(t_heap *h);
int			heap_push(t_heap *h, t_request req);
t_request	heap_pop(t_heap *h);
t_request	*heap_top(t_heap *h);