/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   codexion.h                                         :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: faribeir <faribeir@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/30 13:28:02 by faribeir          #+#    #+#             */
/*   Updated: 2026/12/30 13:28:11 by faribeir         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#ifndef CODEXION_H
# define CODEXION_H

# include <stdio.h>
# include <stdlib.h>
# include <unistd.h>
# include <limits.h>
# include <pthread.h>
# include <sys/time.h>

typedef enum e_sched
{
	FIFO,
	EDF
}	t_sched;

typedef struct s_params
{
	long	time_to_burnout;
	long	number_of_coders;
	long	time_to_compile;
	long	time_to_debug;
	long	time_to_refactor;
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

typedef struct s_dongle
{
	pthread_mutex_t	mutex;
	pthread_cond_t	cond;
	int				in_use;
	long			available_at;
	t_heap			queue;
}	t_dongle;

typedef struct s_coder
{
	int				id;
	pthread_t		thread;
	pthread_mutex_t	state_mutex;
	long			last_compile_start;
	long			compiles_done;
	t_dongle		*first;
	t_dongle		*second;
	struct s_sim	*sim;
}	t_coder;

typedef struct s_sim
{
	t_params		params;
	long			start_time;
	int				stop;
	long			next_ticket;
	pthread_mutex_t	stop_mutex;
	pthread_mutex_t	log_mutex;
	pthread_mutex_t	ticket_mutex;
	int				mutexes_ready;
	long			dongles_ready;
	long			coders_ready;
	long			threads_ready;
	int				monitor_ready;
	pthread_t		monitor;
	t_dongle		*dongles;
	t_coder			*coders;
}	t_sim;

int			ft_is_valid_number(const char *str);
int			ft_strcmp(const char *s1, const char *s2);
int			ft_to_long(char *str, long min, long *out);

int			ft_validate_args(char **argv);
int			ft_is_valid_scheduler(char *str);
int			ft_init_params(char **argv, t_params *p);

int			heap_init(t_heap *h, int capacity);
void		heap_free(t_heap *h);
int			heap_push(t_heap *h, t_request req);
t_request	heap_pop(t_heap *h);
t_request	*heap_top(t_heap *h);

void		heap_sift_up(t_heap *h, int i);
void		heap_sift_down(t_heap *h, int i);

int			ft_init_sim(t_sim *sim);
int			ft_init_dongles(t_sim *sim);
int			ft_init_coders(t_sim *sim);
void		ft_destroy_sim(t_sim *sim);

long		ft_now_ms(void);
int			ft_is_stopped(t_sim *sim);
void		ft_sleep(t_sim *sim, long ms);

void		ft_log(t_coder *coder, char *message);

void		*ft_coder_routine(void *arg);
int			ft_start_threads(t_sim *sim);
void		ft_join_threads(t_sim *sim);
void		ft_set_stop(t_sim *sim);

void		ft_lock_pair(t_coder *coder);
void		ft_unlock_pair(t_coder *coder);
void		ft_push_requests(t_coder *coder);
void		ft_wait_dongle(t_dongle *dongle);
int			ft_take_dongles(t_coder *coder);
void		ft_release_dongles(t_coder *coder);

void		*ft_monitor_routine(void *arg);

#endif
