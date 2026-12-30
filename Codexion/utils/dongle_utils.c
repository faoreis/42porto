/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   dongle_utils.c                                     :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: faribeir <faribeir@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/30 13:29:59 by faribeir          #+#    #+#             */
/*   Updated: 2026/12/30 13:30:01 by faribeir         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

void	ft_lock_pair(t_coder *coder)
{
	pthread_mutex_lock(&coder->first->mutex);
	pthread_mutex_lock(&coder->second->mutex);
}

void	ft_unlock_pair(t_coder *coder)
{
	pthread_mutex_unlock(&coder->second->mutex);
	pthread_mutex_unlock(&coder->first->mutex);
}

static long	request_key(t_coder *coder)
{
	t_sim	*sim;
	long	key;

	sim = coder->sim;
	if (sim->params.scheduler == EDF)
		return (coder->last_compile_start + sim->params.time_to_burnout);
	pthread_mutex_lock(&sim->ticket_mutex);
	key = sim->next_ticket;
	sim->next_ticket++;
	pthread_mutex_unlock(&sim->ticket_mutex);
	return (key);
}

void	ft_push_requests(t_coder *coder)
{
	t_request	req;

	ft_lock_pair(coder);
	req.key = request_key(coder);
	req.coder_id = coder->id;
	heap_push(&coder->first->queue, req);
	heap_push(&coder->second->queue, req);
	ft_unlock_pair(coder);
}

void	ft_wait_dongle(t_dongle *dongle)
{
	struct timeval	now;
	struct timespec	limit;

	gettimeofday(&now, NULL);
	limit.tv_sec = now.tv_sec;
	limit.tv_nsec = now.tv_usec * 1000L + 1000000L;
	if (limit.tv_nsec >= 1000000000L)
	{
		limit.tv_sec++;
		limit.tv_nsec -= 1000000000L;
	}
	pthread_cond_timedwait(&dongle->cond, &dongle->mutex, &limit);
}
