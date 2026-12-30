/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   init.c                                             :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: faribeir <faribeir@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/30 13:29:14 by faribeir          #+#    #+#             */
/*   Updated: 2026/12/30 13:29:17 by faribeir         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

static int	init_sim_mutexes(t_sim *sim)
{
	if (pthread_mutex_init(&sim->stop_mutex, NULL) != 0)
		return (0);
	if (pthread_mutex_init(&sim->log_mutex, NULL) != 0)
	{
		pthread_mutex_destroy(&sim->stop_mutex);
		return (0);
	}
	if (pthread_mutex_init(&sim->ticket_mutex, NULL) != 0)
	{
		pthread_mutex_destroy(&sim->log_mutex);
		pthread_mutex_destroy(&sim->stop_mutex);
		return (0);
	}
	sim->mutexes_ready = 1;
	return (1);
}

int	ft_init_sim(t_sim *sim)
{
	sim->start_time = 0;
	sim->stop = 0;
	sim->next_ticket = 0;
	sim->mutexes_ready = 0;
	sim->dongles_ready = 0;
	sim->coders_ready = 0;
	sim->threads_ready = 0;
	sim->monitor_ready = 0;
	sim->dongles = NULL;
	sim->coders = NULL;
	if (!init_sim_mutexes(sim)
		|| !ft_init_dongles(sim)
		|| !ft_init_coders(sim))
	{
		ft_destroy_sim(sim);
		return (0);
	}
	return (1);
}
