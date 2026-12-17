typedef struct s_request
{
	long	key;
	int		coder_id;
}	t_request;

typedef struct s_heap
{
	t_request	*data;
	int			size;
	int			capacity;
}	t_heap;

int			heap_init(t_heap *h, int capacity);
void		heap_free(t_heap *h);
int			heap_push(t_heap *h, t_request req);
t_request	heap_pop(t_heap *h);
t_request	*heap_top(t_heap *h);