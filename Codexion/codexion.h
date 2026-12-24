#ifndef CODEXION_H
# define CODEXION_H

# include <stdio.h>
# include <stdlib.h>
# include <unistd.h>
# include <limits.h>

typedef enum e_sched
{
	FIFO,
	EDF
}	t_sched;


typedef struct s_params
{
    long	number_of_coders;
    long    time_to_burnout;
    long    time_to_compile;
    long    time_to_debug;
    long    time_to_refactor;
    long	number_of_compiles_required;
    long	dongle_cooldown;
    t_sched	scheduler;
}	t_params;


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


int ft_is_valid_number(const char *str);
int	ft_strcmp(const char *s1, const char *s2);
int	ft_to_long(char *str, long min, long *out);

int ft_validate_args(char **argv);
int ft_is_valid_scheduler(char *str);
int	ft_init_params(char **argv, t_params *p);

int			heap_init(t_heap *h, int capacity);
void		heap_free(t_heap *h);
int			heap_push(t_heap *h, t_request req);
t_request	heap_pop(t_heap *h);
t_request	*heap_top(t_heap *h);

void		heap_sift_up(t_heap *h, int i);
void		heap_sift_down(t_heap *h, int i);

#endif
